using System.Buffers.Binary;
using System.IO.Compression;
using System.Text;
using System.Xml.Linq;
using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;

internal static partial class Pack
{
    // NCR 3.5.4 以 m_paths 的放置顺序将包内编号映射到新城市中的路段和节点。
    sealed class NcrPlan
    {
        public const string Key="PM109NCR";
        public static readonly ModInfo[] Mods=[
            new(){modName="Node Controller Renewal",modWorkshopID=2472062376UL},
            new(){modName="Harmony",modWorkshopID=2040656402UL}];

        record Arm(ushort Id,string Name,bool Incoming,int HalfWidth,Vector3 Far,Vector3 Target);
        record Node(ushort Id,Vector3 Point)
        {
            public readonly List<Arm> Arms=new();
        }
        readonly Dictionary<(float,float,float),Node> nodes=new();
        readonly MemoryStream map=new();

        Node GetNode(Vector3 p)
        {
            var key=(p.x,p.y,p.z);
            if (!nodes.TryGetValue(key,out var node))
                nodes.Add(key,node=new Node(checked((ushort)(nodes.Count+1)),p));
            return node;
        }

        public void AddPath(string name,string kind,Vector3 a,Vector3 b,Vector3 target)
        {
            var start=GetNode(a);
            var end=GetNode(b);
            var id=checked((ushort)(map.Length/6+1));
            int half=kind=="R"?4:8;
            start.Arms.Add(new Arm(id,name,false,half,b,target));
            end.Arms.Add(new Arm(id,name,true,half,a,target));
            Span<byte> row=stackalloc byte[6];
            BinaryPrimitives.WriteUInt16BigEndian(row,id);
            BinaryPrimitives.WriteUInt16BigEndian(row[2..],start.Id);
            BinaryPrimitives.WriteUInt16BigEndian(row[4..],end.Id);
            map.Write(row);
        }

        static float Length(Vector3 v)=>MathF.Sqrt(Vector3.Dot(v,v));
        // 用包内二次曲线和弦长估算端部位置，给两侧路肩间留 2 米，至相邻节点留 9 米。
        static float Cut(Vector3 p,Arm a,Arm b)
        {
            Vector3 Sample(Arm arm,float distance)
            {
                float t=distance/Length(arm.Far-p);
                return p*((1-t)*(1-t))+arm.Target*(2*t*(1-t))+arm.Far*(t*t);
            }
            float max=Math.Min(Length(a.Far-p),Length(b.Far-p))-9;
            for (float s=8;s<=max;s+=.5f)
                if (Length(Sample(a,s)-Sample(b,s))>=a.HalfWidth+b.HalfWidth+2) return s;
            throw new InvalidDataException($"无法为 {a.Name} 与 {b.Name} 预留净距");
        }

        static XElement Fork(Node node)
        {
            var p=node.Point;
            if (node.Arms.Any(a=>a.Far.y!=p.y)) throw new InvalidDataException("分合流口两侧应等高");
            var groups=node.Arms.GroupBy(a=>a.Incoming);
            var trunk=groups.Single(g=>g.Count()==1).Single();
            var pair=groups.Single(g=>g.Count()==2).ToArray();
            // 主线优先选较宽的道路，同宽时沿转角最小的方向延续。
            var through=pair.OrderByDescending(a=>a.HalfWidth)
                .ThenBy(a=>Vector3.Dot(trunk.Target-p,a.Target-p)/Length(a.Target-p)).First();
            float offset=Cut(p,pair[0],pair[1]);
            int stem=trunk.HalfWidth==8?10:8;
            if (Length(trunk.Far-p)<stem+9) throw new InvalidDataException(trunk.Name);
            var config=new XElement("N",new XAttribute("Id",node.Id),new XAttribute("T",5));
            foreach (var arm in node.Arms)
            {
                var end=new XElement("SE",new XAttribute("Id",arm.Id),new XAttribute("M",1),
                    new XAttribute("KD",0),new XAttribute("O",arm==trunk?stem:offset));
                foreach (var key in new[]{"RA","NM","FNL","SA","TA","S","DH"}) end.SetAttributeValue(key,0);
                foreach (var key in new[]{"ST","CL","FS"}) end.SetAttributeValue(key,1);
                config.Add(end);
            }
            var (first,second)=trunk.Incoming?(trunk,through):(through,trunk);
            config.Add(new XElement("MR",new XAttribute("F",first.Id),
                new XAttribute("S",second.Id),new XAttribute("A",0)));
            Console.WriteLine($"NCR {node.Id} {first.Name} → {second.Name}  单支 {stem} m，双支 {offset} m");
            return config;
        }

        public Asset Save(Package package)
        {
            var forks=nodes.Values.Where(n=>n.Point.y>0 && n.Arms.Count==3).OrderBy(n=>n.Id).Select(Fork);
            var config=new XElement("NodeController",new XAttribute("V","3.5.4"),forks);
            using var compressed=new MemoryStream();
            using (var zip=new GZipStream(compressed,CompressionMode.Compress,true))
                zip.Write(Encoding.UTF8.GetBytes(config.ToString(SaveOptions.DisableFormatting)));
            var data=new Dictionary<string,byte[]>{
                ["NodeController.Data"]=compressed.ToArray(),["NodeController.Map"]=map.ToArray()};
            void WriteData(PackageWriter w)
            {
                if (!PackageHelper.CustomSerialize(package,data,w)) throw new InvalidDataException("无法写入节点数据");
            }
            return Add<AssetDataWrapper.UserAssetData>(package,"UserAssetData",Package.AssetType.Object,
                w=>Fields<AssetDataWrapper.UserAssetData>(w,("m_AssetData",(Action<PackageWriter>)WriteData)));
        }

        public static void Verify(CustomAssetMetaData meta)
        {
            if (meta.userDataRef?.name!="UserAssetData" ||
                !meta.mods.Select(m=>m.modWorkshopID).SequenceEqual(Mods.Select(m=>m.modWorkshopID)))
                throw new InvalidDataException("NCR 依赖或配置引用异常");
            var data=meta.userDataRef.Instantiate<AssetDataWrapper.UserAssetData>().Data;
            using var zip=new GZipStream(new MemoryStream(data["NodeController.Data"]),CompressionMode.Decompress);
            if (XElement.Load(zip).Elements("N").Count()!=16 || data["NodeController.Map"].Length!=6*Lines.Length)
                throw new InvalidDataException("NCR 节点或映射数量异常");
        }
    }
}
