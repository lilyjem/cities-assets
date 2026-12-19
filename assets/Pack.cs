using System.Globalization;
using System.Reflection;
using ColossalFramework.Globalization;
using ColossalFramework.Packaging;
using ColossalFramework.UI;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    const string Title="上海 · 延安东路立交";
    const string PierName="PM109Pier";
    const string RoadClass="Small Road";
    const string Info="基于公开地图数据制作的五层互通立交（右行），东西高架接口 8 米、南北高架接口 20 米，建议在平整空地以默认高度放置。道路数据 © OpenStreetMap 贡献者。";
    const string PierInfo="中央标志性艺术支柱，银钢柱身配九龙盘绕铜雕纹饰与四层十字盖梁，高约 30 米。";
    const string HomeShortInfo="现代滨江 S 形双翼超高层住宅，16×16 格 · 5 级 · 1,600 户。";
    const string HomeInfo="现代滨江 S 形双翼超高层住宅，采用蓝灰曲面玻璃幕墙与三层夜景裙房设计，楼高 209 米，配阶梯景观花坛、屋面空中花园与原版广场绿化夜灯，可容纳 1,600 户家庭。16×16 格沿街放置，需启用 Ploppable RICO Revisited。";
    const string MallShortInfo="大型双塔空中连廊商业综合体，16×16 格 · 3 级 · 1,200 岗位 · 1,024 消费位。";
    const string MallInfo="大型现代都市商业综合体，采用 152 米/122 米错落双塔、标志性高空双层玻璃连廊与六层暖光玻璃裙房设计，配喷泉广场、阶梯花坛、屋面退台花园与原版绿化夜灯，提供 1,200 个就业岗位与 1,024 个同时消费位。16×16 格沿街放置，需启用 Ploppable RICO Revisited。";
    const string FactoryShortInfo="零污染透明玻璃智造超级工厂，16×16 格 · 3 级一般工业 · 1,200 岗位 · 409 产能。";
    const string FactoryInfo="现代零污染公园式透明玻璃工厂，采用 48 米圆柱玻璃立体成品展示塔、全通透落地玻璃装配大厅、屋顶光伏阵列与镜面水庭花园设计，零土地与零噪音污染，提供 1,200 个就业岗位与 409 满级一般工业产能稳定供应商业区。16×16 格沿街放置，需启用 Ploppable RICO Revisited。";
    const string OfficeShortInfo="现代双翼巨拱超高层 CBD 办公地标，16×16 格 · 3 级办公 · 2,000 岗位。";
    const string OfficeInfo="现代滨江双翼超高层 CBD 金融办公地标，楼高 260 米，采用对称弧面展翼双塔、中央 45 米跨度月门钢结构悬挑巨拱、高空生态天桥与流线幕墙竖肋设计，配钱塘潮涌镜面水廊、弧形曲线绿岛与现代下沉雕塑广场，零污染且无货运车流压力，提供 2,000 个高学历办公岗位。16×16 格沿街放置，需启用 Ploppable RICO Revisited。";

    // 文件中的类型名要可被游戏自带的 Mono 解析。
    static void Header(PackageWriter w,Type type,string name=null)
    {
        w.Write(false);
        const string legacy="mscorlib, Version=2.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089";
        w.Write(type.Assembly==typeof(string).Assembly
            ? type.FullName.Replace(typeof(string).Assembly.FullName,legacy)+", "+legacy
            : type.AssemblyQualifiedName);
        if (name!=null) w.Write(name);
    }

    static void Fields<T>(PackageWriter w,params (string name,object value)[] fields)
    {
        w.Write(fields.Length);
        foreach (var (name,value) in fields)
        {
            var field=typeof(T).GetField(name,BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic)
                ?? throw new MissingFieldException(typeof(T).Name,name);
            Header(w,field.FieldType,name);
            if (value is Action<PackageWriter> custom) custom(w);
            else if (value is Asset asset) w.Write(asset);
            else if (value is string text) w.Write(text);
            else w.WriteUnityType(value);
        }
    }

    static Asset Add<T>(Package package,string key,Kind kind,Action<PackageWriter> write)
    {
        using var body=new MemoryStream();
        using var writer=new PackageWriter(body);
        Header(writer,typeof(T),key);
        write(writer);
        writer.Flush();
        return package.AddAsset(key,body.ToArray(),kind);
    }

    static void ObjectStart(PackageWriter w,int extra,int layer=0)
    {
        w.Write("Untagged"); w.Write(layer); w.Write(false); w.Write(extra+1);
        Header(w,typeof(Transform));
        w.Write(new Vector3(0,0,0));
        w.Write(new Quaternion(0,0,0,1));
        w.Write(new Vector3(1,1,1));
    }

    static Asset Texture(Package p,string name,byte[] png,bool linear=false) =>
        Add<Texture2D>(p,name,Kind.Texture,w=>{
            w.Write(linear); w.Write(1); w.Write(png.Length); w.Write(png);
        });

    static void Atlas(PackageWriter w)
    {
        byte[] thumbnail=File.ReadAllBytes("assets/thumb.png");
        w.Write("PM109Atlas");
        w.Write(thumbnail.Length); w.Write(thumbnail);
        w.Write("UI/Default UI Shader"); w.Write(0);
        string[] states={"","Focused","Hovered","Pressed","Disabled"};
        w.Write(states.Length);
        foreach (string suffix in states)
        {
            w.Write(0f); w.Write(0f); w.Write(1f); w.Write(1f);
            w.Write("PM109Thumb"+suffix);
        }
    }

    static readonly Lazy<string[]> RoadLines=new(()=>File.ReadAllLines("game/Yanan.txt"));
    static string[] Lines => RoadLines.Value;

    static void Paths(PackageWriter w,NcrPlan plan)
    {
        w.Write(Lines.Length);
        foreach (string row in Lines)
        {
            var f=row.Split(' ');
            float F(int col)=>float.Parse(f[col],CultureInfo.InvariantCulture);
            var a=new Vector3(F(2),F(3),-F(4));
            var b=new Vector3(F(5),F(6),-F(7));
            var u=new Vector3(F(8),0,-F(9));
            var v=new Vector3(-F(10),0,F(11));
            string road=f[1] switch { "H"=>"Highway Elevated","R"=>"HighwayRampElevated","G"=>"Oneway Road",_=>throw new InvalidDataException(row) };
            var target=Target(a,b,u,v);
            plan?.AddPath(f[0],f[1],a,b,target);
            w.Write(road);
            w.Write(new[]{a,b});
            w.Write(new[]{target});
            w.Write(false); w.Write(.1f);
            w.Write(new bool[2]); w.Write(new int[2]); w.Write(new bool[2]);
            w.Write(false); w.Write(false);
        }
    }

    // 交叉口的每个曲段只保存一个切线目标。近直线与反曲段应避免向远方延长。
    static Vector3 Target(Vector3 a,Vector3 b,Vector3 u,Vector3 v)
    {
        var d=b-a;
        var mid=(a+b)*.5f;
        float cross(Vector3 p,Vector3 q)=>p.x*q.z-p.z*q.x;
        float determinant=cross(u,v);
        float length=MathF.Sqrt(d.x*d.x+d.z*d.z);
        if (MathF.Abs(determinant)<1e-5f ||
            (Vector3.Dot(u,v)<-.999f && Vector3.Dot(u,d)>.999f*length)) return mid;
        float s=cross(d,v)/determinant,t=cross(d,u)/determinant;
        if (s<.35f*length || t<.35f*length || s>.65f*length || t>.65f*length)
            return mid+(u+v)*(length*.125f);
        return mid+(u*s+v*t)*.5f;
    }

    static void Metadata(Package p,string key,Asset obj,Asset picture,bool prop,string title,int triangles=0,int lod=0,Asset userData=null)
    {
        bool home=key==Residence, mall=key==Commercial, plant=key==Factory, office=key==Office, building=home||mall||plant||office;
        void Mods(PackageWriter writer)
        {
            if (userData==null) { writer.Write(0); return; }
            writer.Write(NcrPlan.Mods.Length);
            foreach (var mod in NcrPlan.Mods)
                if (!PackageHelper.CustomSerialize(p,mod,writer)) throw new InvalidDataException(mod.modName);
        }
        List<(string,object)> fields=[
                ("name",title),("assetRef",obj),("imageRef",picture),
                ("steamPreviewRef",picture),("timeStamp",new DateTime(2026,12,18,0,0,0,DateTimeKind.Utc)),
                ("type",prop?CustomAssetMetaData.Type.Prop:CustomAssetMetaData.Type.Building),
                ("steamTags",new[]{home?"Residential High":mall?"Commercial High":plant?"Industrial":office?"Office":prop?"Prop":"Intersection"}),("mods",(Action<PackageWriter>)Mods),
                ("guid",new Guid(Convert.FromHexString(obj.checksum)).ToString()),
                ("width",building?16:0),("length",building?16:0),
                ("level",home?ItemClass.Level.Level5:mall||plant||office?ItemClass.Level.Level3:ItemClass.Level.Level1),
                ("service",home?ItemClass.Service.Residential:mall?ItemClass.Service.Commercial:plant?ItemClass.Service.Industrial:office?ItemClass.Service.Office:ItemClass.Service.Road),
                ("subService",home?ItemClass.SubService.ResidentialHigh:mall?ItemClass.SubService.CommercialHigh:plant?ItemClass.SubService.IndustrialGeneric:office?ItemClass.SubService.OfficeGeneric:ItemClass.SubService.None),
                ("vehicleType",prop||building?VehicleInfo.VehicleType.None:VehicleInfo.VehicleType.Car),
                ("triangles",triangles),("lodTriangles",lod)];
        if (userData!=null) fields.Add(("userDataRef",userData));
        Add<CustomAssetMetaData>(p,key,UserAssetType.CustomAssetMetaData,w=>Fields<CustomAssetMetaData>(w,fields.ToArray()));
        string description=home?HomeInfo:mall?MallInfo:plant?FactoryInfo:office?OfficeInfo:prop?PierInfo:userData==null?Info:"内含盘龙柱与 16 处分合流节点优化，需启用 Harmony 与 Node Controller Renewal。"+Info;
        string shortDesc=home?HomeShortInfo:mall?MallShortInfo:plant?FactoryShortInfo:office?OfficeShortInfo:description;
        var locale=new Locale();
        foreach (string id in prop?new[]{"PROPS_TITLE","PROPS_DESC"}:new[]{"BUILDING_TITLE","BUILDING_DESC","BUILDING_SHORT_DESC"})
            locale.AddLocalizedString(new Locale.Key{m_Identifier=id,m_Key=obj.name},
                id.EndsWith("TITLE")?title:id.EndsWith("SHORT_DESC")?shortDesc:description);
        p.AddAsset(key+"_Locale",locale);
    }

    static void Write(Package p,bool pier)
    {
        string key=p.packageName;
        var plan=key==NcrPlan.Key?new NcrPlan():null;
        Asset photo=Texture(p,key+"_Snapshot",File.ReadAllBytes("assets/snapshot.png"));
        if (pier) AddPier(p,photo);
        Asset gen=Add<BuildingInfoGen>(p,key+"_Gen",Kind.Object,w=>
            Fields<BuildingInfoGen>(w,("m_size",new Vector3()),("m_min",new Vector3()),("m_max",new Vector3()),
                ("m_baseArea",Array.Empty<Vector2>()),("m_baseNormals",Array.Empty<Vector2>()),
                ("m_walkLevel",Array.Empty<float>()),("m_heights",Array.Empty<float>())));
        var obj=Add<GameObject>(p,key+"_Data",Kind.Object,w=>{
            ObjectStart(w,2);
            Header(w,typeof(BuildingInfo));
            Action<PackageWriter> props=writer=>{
                writer.Write(pier?1:0);
                if (!pier) return;
                writer.Write(key+"."+PierName+"_Data");
                writer.Write(""); writer.Write(new Vector3()); writer.Write(0f); writer.Write(100); writer.Write(false);
            };
            Fields<BuildingInfo>(w,("m_class",RoadClass),("m_generatedInfo",gen),
                ("m_placementStyle",ItemClass.Placement.Manual),("m_placementMode",BuildingInfo.PlacementMode.OnGround),
                ("m_zoningMode",BuildingInfo.ZoningMode.NotZoning),("m_cellWidth",0),("m_cellLength",0),
                ("m_flattenTerrain",false),("m_AssetEditorTemplate",false),("m_useColorVariations",false),
                ("m_UICategory","RoadsIntersection"),("m_UIEditorCategory","RoadsIntersection"),
                ("m_Atlas",(Action<PackageWriter>)Atlas),("m_Thumbnail","PM109Thumb"),
                ("m_paths",(Action<PackageWriter>)(r=>Paths(r,plan))),("m_props",props));
            Header(w,typeof(IntersectionAI)); w.Write(0);
        });
        Metadata(p,key,obj,photo,false,Title+(plan!=null?" · NCR 精细版":pier?" · 龙柱":" · 纯路网"),
            userData:plan?.Save(p));
    }

    static void Build(string key,bool pier)
    {
        // 临时包避免初始化 Unity 主线程的 PackageManager 事件。
        string path=Path.GetFullPath(key is Residence or Commercial or Factory or Office?$"dist/{key}/{key}.crp":$"dist/{key}.crp");
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        string temp=Path.GetTempFileName();
        try
        {
            using (var seed=new BinaryWriter(File.Create(temp)))
            {
                seed.Write("CRAP".ToCharArray()); seed.Write((ushort)13);
                seed.Write(key); seed.Write(""); seed.Write(0u); seed.Write(key);
                seed.Write(0); seed.Write(seed.BaseStream.Position+8);
            }
            var p=new Package(null,temp,true);
            if (key==Residence) WriteResidence(p);
            else if (key==Commercial) WriteCommercial(p);
            else if (key==Factory) WriteFactory(p);
            else if (key==Office) WriteOffice(p);
            else Write(p,pier);
            var save=typeof(Package).GetMethod("Save",BindingFlags.NonPublic|BindingFlags.Instance,null,
                new[]{typeof(string),typeof(Stream),typeof(bool)},null);
            using (var output=File.Create(path))
                save.Invoke(p,new object[]{null,output,false});
            var check=new Package(null,path,true);
            if (check.version!=13 || check.packageMainAsset!=key) throw new InvalidDataException(key);
            var metadata=check.FilterAssets(UserAssetType.CustomAssetMetaData).ToArray();
            if (metadata.Length!=(pier?2:1)) throw new InvalidDataException("元数据条数异常");
            foreach (Asset asset in metadata)
            {
                CustomAssetMetaData meta;
                PackageDeserializer.SetCustomDeserializer(PackageHelper.CustomDeserialize);
                try
                {
                    meta=asset.Instantiate<CustomAssetMetaData>();
                    if (asset.name==NcrPlan.Key) NcrPlan.Verify(meta);
                    else if (meta.mods.Length!=0 || meta.userDataRef!=null) throw new InvalidDataException(asset.name);
                }
                finally { PackageDeserializer.SetCustomDeserializer(null); }
                var locale=check.Find(asset.name+"_Locale").Instantiate<Locale>();
                if (meta.assetRef.name!=asset.name+"_Data" || meta.imageRef==null ||
                    locale==null || meta.steamTags.Length!=1) throw new InvalidDataException(asset.name);
                string id=meta.type==CustomAssetMetaData.Type.Building?"BUILDING_TITLE":"PROPS_TITLE";
                string descId=meta.type==CustomAssetMetaData.Type.Building?"BUILDING_DESC":"PROPS_DESC";
                if (locale.GetUnchecked(new Locale.Key{m_Identifier=id,m_Key=meta.assetRef.name})!=meta.name ||
                    string.IsNullOrEmpty(locale.GetUnchecked(new Locale.Key{m_Identifier=descId,m_Key=meta.assetRef.name})))
                    throw new InvalidDataException("本地化标题或说明与元数据不一致");
                ReadBack.Verify(check,meta,pier);
                Console.WriteLine($"{key}.crp 已读回 {meta.name}  {meta.assetRef.name}  {meta.assetRef.checksum}");
            }
        }
        finally { File.Delete(temp); }
    }
    internal static void Run(string target)
    {
        Directory.CreateDirectory("dist");
        if (target==Residence) { Build(Residence,false); return; }
        if (target==Commercial) { Build(Commercial,false); return; }
        if (target==Factory) { Build(Factory,false); return; }
        if (target==Office) { Build(Office,false); return; }
        if (target!=null) throw new ArgumentException(target);
        Build("PM109Roads",false);
        Build("PM109",true);
        Build(NcrPlan.Key,true);
    }
}
