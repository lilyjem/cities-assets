using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    internal const string Residence="LJ1600";

    // PrefabInfo.InitializePrefab 从 GameObject.layer 取得实际绘制层。
    const int BuildingsLayer=11;

    static void ResidenceAtlas(PackageWriter w)
    {
        var png=File.ReadAllBytes("residence/thumb.png");
        w.Write("Generated Atlas ("+Residence+"_Data)");
        w.Write(png.Length); w.Write(png);
        w.Write("UI/Default UI Shader"); w.Write(2);
        // 单独分配五个按钮和悬停图，坐标从图集左下角起算。
        w.Write(6);
        void Sprite(string name,int x,int y,int width=109,int height=100)
        {
            w.Write(x/512f); w.Write(y/512f); w.Write(width/512f); w.Write(height/512f);
            w.Write(name);
        }
        Sprite("thumb",0,149);
        Sprite("thumbDisabled",111,251);
        Sprite("thumbFocused",0,251);
        Sprite("thumbHovered",0,353);
        Sprite("thumbPressed",111,149);
        Sprite("tooltip",0,0,492,147);
    }

    sealed class MeshArea
    {
        public float Surface, UV;
    }

    static Asset ResidenceMaterial(Package p,string prefix)
    {
        var maps=new Dictionary<string,Asset>();
        foreach (var (slot,suffix) in new[]{("_MainTex","d"),("_XYSMap","XYS"),("_ACIMap","ACI")})
            maps[slot]=Texture(p,prefix+slot,File.ReadAllBytes($"residence/{prefix}_{suffix}.png"),suffix!="d");
        return Add<Material>(p,prefix+"Material",Kind.Material,w=>{
            w.Write("Custom/Buildings/Building/Default");
            w.Write(maps.Count+2);
            w.Write(0); w.Write("_Color"); w.Write(new Color(1,1,1,1));
            w.Write(1); w.Write("_FloorParams"); w.Write(new Vector4(0,5,5.25f,39));
            foreach (var (slot,map) in maps)
            {
                w.Write(3); w.Write(slot); w.Write(false); w.Write(map);
            }
        });
    }

    // 基础版全生物群系通用装饰与树木，零工坊及 DLC 依赖（总数 <= 64）。
    internal static readonly string[] ResidencePropNames=
        {"Flowerbed 02","High Flower Pot 01","High Flower Pot 02","High Bench","StreetLamp01 1"};
    internal static readonly string[] ResidenceTreeNames=
        {"Bush01","Flower Tree 01","Flower Tree 02","Flower Tree 03"};

    static void ResidenceProps(PackageWriter w)
    {
        var items=new List<(string prop,string tree,Vector3 pos,float angle)>();
        void Prop(string name,float x,float y,float z,float angle=0)=>items.Add((name,"",new Vector3(x,y,z),angle));
        void Tree(string name,float x,float y,float z)=>items.Add(("",name,new Vector3(x,y,z),0));
        // Unity 坐标系：+Z 为临街正面，-Z 为背街面，Y 为高度。
        foreach (int s in new[]{-1,1})
        {
            // 临街前广场三段阶梯花坛内的原版花圃、花树与灌木。
            Prop("Flowerbed 02",s*22.5f,.82f,58.9f,90);
            Prop("Flowerbed 02",s*40.5f,.82f,58.9f,90);
            Prop("Flowerbed 02",s*56.2f,.82f,58.9f,90);
            Tree("Flower Tree 01",s*22.5f,.90f,59.1f);
            Tree("Flower Tree 02",s*40.5f,.90f,59.1f);
            Tree("Flower Tree 03",s*56.2f,.90f,59.1f);
            foreach (float x in new[]{17.2f,27.8f,35.8f,45.2f,52.4f,60.0f})
                Tree("Bush01",s*x,.85f,58.9f);
            // 入口雨棚两侧花钵、休息长椅与广场夜灯。
            Prop("High Flower Pot 01",s*13.2f,.74f,60.5f);
            Prop("High Flower Pot 02",s*13.2f,.18f,56.0f);
            Prop("High Bench",s*31.75f,.18f,58.2f);
            Prop("High Bench",s*49.0f,.18f,58.2f);
            foreach (float x in new[]{13.5f,31.75f,49.0f})
                Prop("StreetLamp01 1",s*x,.18f,62.0f);
            // 背街后广场两侧花坛与夜灯。
            Prop("Flowerbed 02",s*41.0f,.82f,-58.9f,90);
            Tree("Flower Tree 01",s*41.0f,.90f,-59.0f);
            foreach (float x in new[]{9.0f,33.0f,49.0f})
                Tree("Bush01",s*x,.85f,-58.9f);
            Prop("StreetLamp01 1",s*21.0f,.18f,-61.8f);
            // 裙房屋面双空中花园（前左 +X/+Z，后右 -X/-Z）。
            Prop("Flowerbed 02",s*34.0f,15.18f,s*36.0f,90);
            Tree("Flower Tree 02",s*27.0f,15.22f,s*36.0f);
            Tree("Flower Tree 03",s*41.0f,15.22f,s*36.0f);
            Tree("Bush01",s*23.0f,15.22f,s*32.0f);
            Tree("Bush01",s*45.0f,15.22f,s*40.0f);
        }
        // 背街中央花坛。
        Prop("Flowerbed 02",0,.82f,-58.9f,90);
        Tree("Flower Tree 01",0,.90f,-59.0f);
        if (items.Count>64) throw new InvalidOperationException("装饰物数量超过游戏 64 上限");
        w.Write(items.Count);
        foreach (var (prop,tree,pos,angle) in items)
        {
            w.Write(prop); w.Write(tree); w.Write(pos); w.Write(angle); w.Write(100); w.Write(true);
        }
    }

    static void WriteResidence(Package p)
    {
        var info=new MeshArea();
        var mesh=Model(p,"main","HomeMesh",out int tris,info);
        var coarse=Model(p,"lod","HomeLODMesh",out int lodTris,new MeshArea());
        var mat=ResidenceMaterial(p,Residence);
        var far=ResidenceMaterial(p,"LOD");
        void Render(PackageWriter w,Asset geometry,Asset material)
        {
            Header(w,typeof(MeshFilter)); w.Write(geometry);
            Header(w,typeof(MeshRenderer)); w.Write(1); w.Write(material);
        }
        var lod=Add<GameObject>(p,"HomeLOD",Kind.Object,w=>{
            ObjectStart(w,2,BuildingsLayer); Render(w,coarse,far);
        });
        var gen=Add<BuildingInfoGen>(p,Residence+"_Gen",Kind.Object,w=>
            Fields<BuildingInfoGen>(w,("m_size",new Vector3(127,209,127)),
                ("m_min",new Vector3(-63.5f,0,-63.5f)),("m_max",new Vector3(63.5f,209,63.5f)),
                ("m_baseArea",new Vector2[]{new(-63.5f,-63.5f),new(-63.5f,63.5f),new(63.5f,63.5f),new(63.5f,-63.5f)}),
                ("m_baseNormals",new Vector2[]{new(-1,0),new(0,1),new(1,0),new(0,-1)}),
                ("m_triangleArea",info.Surface),("m_uvmapArea",info.UV),
                ("m_walkLevel",Array.Empty<float>()),("m_heights",Array.Empty<float>())));
        var obj=Add<GameObject>(p,Residence+"_Data",Kind.Object,w=>{
            ObjectStart(w,4,BuildingsLayer); Render(w,mesh,mat);
            Header(w,typeof(BuildingInfo));
            Fields<BuildingInfo>(w,("m_class","High Residential - Level5"),("m_generatedInfo",gen),
                ("m_lodObject",lod),("m_placementStyle",ItemClass.Placement.Manual),
                ("m_placementMode",BuildingInfo.PlacementMode.Roadside),
                ("m_zoningMode",BuildingInfo.ZoningMode.NotZoning),("m_cellWidth",16),("m_cellLength",16),
                ("m_AssetEditorTemplate",false),("m_flattenTerrain",true),("m_fullPavement",true),("m_useColorVariations",false),
                ("m_Atlas",(Action<PackageWriter>)ResidenceAtlas),
                ("m_Thumbnail","thumb"),("m_InfoTooltipThumbnail","tooltip"),("m_paths",(Action<PackageWriter>)(r=>r.Write(0))),
                ("m_props",(Action<PackageWriter>)ResidenceProps));
            Header(w,typeof(ResidentialBuildingAI)); w.Write(0);
        });
        var photo=Texture(p,Residence+"_Snapshot",File.ReadAllBytes("residence/snapshot.png"));
        Metadata(p,Residence,obj,photo,false,"钱江 · 双湾云邸",tris,lodTris);
    }
}
