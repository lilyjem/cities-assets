using System.Reflection;
using System.Runtime.CompilerServices;
using ColossalFramework.Packaging;
using ColossalFramework.UI;
using UnityEngine;

// 在独立控制台进程中验证托管反序列化。只有 Unity 场景、渲染器和资源目录使用占位对象。
internal static class ReadBack
{
    static T Stub<T>() => (T)RuntimeHelpers.GetUninitializedObject(typeof(T));

    static void Register<T>(string key) where T:PrefabInfo
    {
        var registry=(Dictionary<string,PrefabCollection<T>.PrefabData>)typeof(PrefabCollection<T>)
            .GetField("m_prefabDict",BindingFlags.NonPublic|BindingFlags.Static).GetValue(null);
        registry[key]=new PrefabCollection<T>.PrefabData{m_name=key,m_prefab=Stub<T>()};
    }

    static object Resolve(Package package,Type type,PackageReader reader)
    {
        if (type==typeof(BuildingInfo.PathInfo) || type==typeof(BuildingInfo.Prop))
            return PackageHelper.CustomDeserialize(package,type,reader);
        if (type==typeof(ItemClass))
        {
            if (reader.ReadString()!="Small Road") throw new InvalidDataException("道路类引用异常");
            return Stub<ItemClass>();
        }
        if (type==typeof(BuildingInfoGen) || type==typeof(PropInfoGen) || type==typeof(GameObject))
        {
            var asset=reader.ReadAsset(package);
            using var part=new PackageReader(asset.GetStream());
            if (part.ReadBoolean() || Type.GetType(part.ReadString(),true)!=type) throw new InvalidDataException(asset.name);
            return RuntimeHelpers.GetUninitializedObject(type);
        }
        if (type==typeof(UITextureAtlas))
        {
            reader.ReadString(); reader.ReadByteArray(); reader.ReadString(); reader.ReadInt32();
            int count=reader.ReadInt32();
            for (int i=0;i<count;i++) { reader.ReadVector4(); reader.ReadString(); }
            return Stub<UITextureAtlas>();
        }
        return null;
    }

    public static void Verify(Package package,CustomAssetMetaData meta,bool pier)
    {
        foreach (var road in new[]{"Highway Elevated","HighwayRampElevated","Oneway Road"}) Register<NetInfo>(road);
        if (pier) Register<PropInfo>(package.packageName+".PM109Pier_Data");
        PackageDeserializer.SetCustomDeserializer(Resolve);
        try
        {
            using var r=new PackageReader(meta.assetRef.GetStream());
            long end=r.BaseStream.Position+meta.assetRef.size;
            Type Header()=>r.ReadBoolean()?null:Type.GetType(r.ReadString(),true);
            if (Header()!=typeof(GameObject) || r.ReadString()!=meta.assetRef.name) throw new InvalidDataException();
            r.ReadString();r.ReadInt32();r.ReadBoolean();
            int count=r.ReadInt32();
            var method=typeof(PackageDeserializer).GetMethod("DeserializeMonoBehaviour",BindingFlags.NonPublic|BindingFlags.Static);
            for (int i=0;i<count;i++)
            {
                var type=Header();
                if (type==typeof(Transform)) { r.ReadVector3();r.ReadQuaternion();r.ReadVector3(); }
                else if (type==typeof(MeshFilter)) r.ReadAsset(package);
                else if (type==typeof(MeshRenderer)) { int n=r.ReadInt32();while(n-->0)r.ReadAsset(package); }
                else
                {
                    var component=RuntimeHelpers.GetUninitializedObject(type);
                    method.Invoke(null,new object[]{package,component,r});
                    if (component is BuildingInfo b)
                    {
                        if (b.m_paths.Length!=318 || b.m_paths.Any(x=>x.m_netInfo is null || x.m_nodes.Length!=2 ||
                            x.m_curveTargets.Length!=1 || x.m_invertSegments) ||
                            b.m_props.Length!=(pier?1:0) || b.m_props.Any(x=>x.m_prop is null))
                            throw new InvalidDataException("游戏反序列化后路网或装饰物异常");
                        Console.WriteLine($"已在占位资源目录下读回 {b.m_paths.Length} 段道路、{b.m_props.Length} 件装饰物");
                    }
                }
            }
            if (r.BaseStream.Position!=end) throw new InvalidDataException("对象尾部数据异常");
        }
        finally { PackageDeserializer.SetCustomDeserializer(null); }
    }
}
