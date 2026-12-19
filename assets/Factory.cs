using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    internal const string Factory="QT1200";

    // 基础版全生物群系通用水庭喷泉、花坛绿化、公园乔木、长椅与路灯（零工坊及 DLC 依赖，总数 <= 64）。
    internal static readonly string[] FactoryPropNames=
        {"Large Fountain","Small Fountain","Flowerbed 02","High Flower Pot 01","High Flower Pot 02","High Flower Pot 03","High Bench","StreetLamp01 1"};
    internal static readonly string[] FactoryTreeNames=
        {"Bush01","Tree2variant","Flower Tree 01","Flower Tree 02","Flower Tree 03"};

    static void FactoryAtlas(PackageWriter w)
    {
        var png=File.ReadAllBytes("factory/thumb.png");
        w.Write("Generated Atlas ("+Factory+"_Data)");
        w.Write(png.Length); w.Write(png);
        w.Write("UI/Default UI Shader"); w.Write(2);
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

    static Asset FactoryMaterial(Package p,string prefix)
    {
        var maps=new Dictionary<string,Asset>();
        foreach (var (slot,suffix) in new[]{("_MainTex","d"),("_XYSMap","XYS"),("_ACIMap","ACI")})
            maps[slot]=Texture(p,prefix+slot,File.ReadAllBytes($"factory/{prefix}_{suffix}.png"),suffix!="d");
        return Add<Material>(p,prefix+"Material",Kind.Material,w=>{
            w.Write("Custom/Buildings/Building/Default");
            w.Write(maps.Count+2);
            w.Write(0); w.Write("_Color"); w.Write(new Color(1,1,1,1));
            w.Write(1); w.Write("_FloorParams"); w.Write(new Vector4(0,6,6,12));
            foreach (var (slot,map) in maps)
            {
                w.Write(3); w.Write(slot); w.Write(false); w.Write(map);
            }
        });
    }

    static void FactoryProps(PackageWriter w)
    {
        var items=new List<(string prop,string tree,Vector3 pos,float angle)>();
        void Prop(string name,float x,float y,float z,float angle=0)=>items.Add((name,"",new Vector3(x,y,z),angle));
        void Tree(string name,float x,float y,float z)=>items.Add(("",name,new Vector3(x,y,z),0));
        // Unity 坐标系：+Z 为临街正面，-Z 为背街货运面，Y 为高度。
        // 1) 前西侧镜面水庭喷泉与水桥入口花钵。
        Prop("Large Fountain",25.5f,.56f,46.5f);
        Prop("Small Fountain",50.0f,.56f,46.5f);
        Prop("Small Fountain",50.0f,.56f,16.0f);
        Prop("High Flower Pot 03",34.0f,.18f,57.5f);
        Prop("High Flower Pot 03",42.0f,.18f,57.5f);
        // 2) 主入口雨棚台座与玻璃大门花钵。
        Prop("High Flower Pot 01",12.5f,.74f,39.5f);
        Prop("High Flower Pot 01",-26.5f,.74f,39.5f);
        Prop("High Flower Pot 02",6.0f,.18f,31.5f);
        Prop("High Flower Pot 02",-20.0f,.18f,31.5f);
        // 3) 前东侧三处公园阶梯花坛与绿地花园。
        Prop("Flowerbed 02",-5.0f,.80f,55.5f,90);
        Tree("Flower Tree 01",-5.0f,.86f,55.6f);
        Tree("Bush01",-13.0f,.82f,55.5f);
        Tree("Bush01",3.0f,.82f,55.5f);
        Prop("Flowerbed 02",-36.0f,.80f,55.5f,90);
        Tree("Flower Tree 02",-36.0f,.86f,55.6f);
        Tree("Bush01",-45.0f,.82f,55.5f);
        Tree("Bush01",-27.0f,.82f,55.5f);
        Prop("Flowerbed 02",-52.5f,.80f,40.5f,90);
        Tree("Flower Tree 03",-52.5f,.82f,44.5f);
        Tree("Flower Tree 01",-52.5f,.82f,36.5f);
        Tree("Bush01",-57.5f,.82f,40.5f);
        Tree("Bush01",-47.5f,.82f,40.5f);
        // 4) 滨水与公园广场长椅。
        Prop("High Bench",15.0f,.18f,32.0f,270);
        Prop("High Bench",15.0f,.18f,46.0f,270);
        Prop("High Bench",11.0f,.18f,55.5f);
        Prop("High Bench",-20.0f,.18f,55.5f);
        Prop("High Bench",-52.5f,.18f,55.5f);
        Prop("High Bench",-7.0f,.18f,46.5f);
        // 5) 园区外围乔木与灌木（营造公园中的透明工厂氛围）。
        foreach (float z in new[]{2.0f,-16.0f,-34.0f,-52.0f})
            Tree("Tree2variant",60.5f,.18f,z);
        Tree("Flower Tree 02",60.5f,.18f,48.0f);
        Tree("Flower Tree 03",60.5f,.18f,28.0f);
        foreach (float z in new[]{55.0f,38.0f,18.0f})
            Tree("Bush01",59.5f,.18f,z);
        Tree("Bush01",-60.5f,.18f,55.0f);
        Tree("Bush01",-60.5f,.18f,22.0f);
        // 6) 背街西侧花园带（柔化后勤视野，东侧留空供货车进出装卸月台）。
        Prop("Flowerbed 02",26.0f,.80f,-57.5f,90);
        Prop("Flowerbed 02",44.0f,.80f,-57.5f,90);
        Tree("Flower Tree 01",25.0f,.86f,-57.5f);
        Tree("Flower Tree 03",45.0f,.86f,-57.5f);
        foreach (float x in new[]{19.5f,35.0f,50.5f})
            Tree("Bush01",x,.82f,-57.5f);
        // 7) 滨水步道、前广场与后勤月台夜灯。
        foreach (float x in new[]{56.0f,42.5f,33.5f,12.5f,-20.0f,-52.5f})
            Prop("StreetLamp01 1",x,.18f,61.5f);
        Prop("StreetLamp01 1",15.0f,.18f,50.0f);
        Prop("StreetLamp01 1",15.0f,.18f,38.0f);
        Prop("StreetLamp01 1",-7.0f,.18f,45.0f);
        Prop("StreetLamp01 1",-36.0f,.18f,45.0f);
        foreach (float x in new[]{10.0f,-24.0f,-56.0f})
            Prop("StreetLamp01 1",x,.18f,-61.0f);
        if (items.Count>64) throw new InvalidOperationException("装饰物数量超过游戏 64 上限");
        w.Write(items.Count);
        foreach (var (prop,tree,pos,angle) in items)
        {
            w.Write(prop); w.Write(tree); w.Write(pos); w.Write(angle); w.Write(100); w.Write(true);
        }
    }

    static void WriteFactory(Package p)
    {
        var info=new MeshArea();
        var mesh=Model(p,"main","FactoryMesh",out int tris,info,"factory");
        var coarse=Model(p,"lod","FactoryLODMesh",out int lodTris,new MeshArea(),"factory");
        var mat=FactoryMaterial(p,Factory);
        var far=FactoryMaterial(p,"LOD");
        void Render(PackageWriter w,Asset geometry,Asset material)
        {
            Header(w,typeof(MeshFilter)); w.Write(geometry);
            Header(w,typeof(MeshRenderer)); w.Write(1); w.Write(material);
        }
        var lod=Add<GameObject>(p,"FactoryLOD",Kind.Object,w=>{
            ObjectStart(w,2,BuildingsLayer); Render(w,coarse,far);
        });
        var gen=Add<BuildingInfoGen>(p,Factory+"_Gen",Kind.Object,w=>
            Fields<BuildingInfoGen>(w,("m_size",new Vector3(127,48,127)),
                ("m_min",new Vector3(-63.5f,0,-63.5f)),("m_max",new Vector3(63.5f,48,63.5f)),
                ("m_baseArea",new Vector2[]{new(-63.5f,-63.5f),new(-63.5f,63.5f),new(63.5f,63.5f),new(63.5f,-63.5f)}),
                ("m_baseNormals",new Vector2[]{new(-1,0),new(0,1),new(1,0),new(0,-1)}),
                ("m_triangleArea",info.Surface),("m_uvmapArea",info.UV),
                ("m_walkLevel",Array.Empty<float>()),("m_heights",Array.Empty<float>())));
        var obj=Add<GameObject>(p,Factory+"_Data",Kind.Object,w=>{
            ObjectStart(w,4,BuildingsLayer); Render(w,mesh,mat);
            Header(w,typeof(BuildingInfo));
            Fields<BuildingInfo>(w,("m_class","Industrial - Level3"),("m_generatedInfo",gen),
                ("m_lodObject",lod),("m_placementStyle",ItemClass.Placement.Manual),
                ("m_placementMode",BuildingInfo.PlacementMode.Roadside),
                ("m_zoningMode",BuildingInfo.ZoningMode.NotZoning),("m_cellWidth",16),("m_cellLength",16),
                ("m_AssetEditorTemplate",false),("m_flattenTerrain",true),("m_fullPavement",true),("m_useColorVariations",false),
                ("m_Atlas",(Action<PackageWriter>)FactoryAtlas),
                ("m_Thumbnail","thumb"),("m_InfoTooltipThumbnail","tooltip"),("m_paths",(Action<PackageWriter>)(r=>r.Write(0))),
                ("m_props",(Action<PackageWriter>)FactoryProps));
            Header(w,typeof(IndustrialBuildingAI)); w.Write(0);
        });
        var photo=Texture(p,Factory+"_Snapshot",File.ReadAllBytes("factory/snapshot.png"));
        Metadata(p,Factory,obj,photo,false,"钱塘 · 澄光智造厂",tris,lodTris);
    }
}
