using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    internal const string Office="QJ2000";

    // 基础版全生物群系通用现代长条花槽、几何树篱、林荫乔木、休憩桌椅与市政路灯（零工坊及 DLC 依赖，总数 <= 64）。
    internal static readonly string[] OfficePropNames=
        {"Plant Pot 01","Plant Pot 03","Plant Pot 04","Plant Pot 05","Hedge 02","High Bench","Park Tableset 02","Park Streetlight 01","streetclock"};
    internal static readonly string[] OfficeTreeNames=
        {"Alder01","Large Shrub","Tree2variant"};

    static void OfficeAtlas(PackageWriter w)
    {
        var png=File.ReadAllBytes("office/thumb.png");
        w.Write("Generated Atlas ("+Office+"_Data)");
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

    static Asset OfficeMaterial(Package p,string prefix)
    {
        var maps=new Dictionary<string,Asset>();
        foreach (var (slot,suffix) in new[]{("_MainTex","d"),("_XYSMap","XYS"),("_ACIMap","ACI")})
            maps[slot]=Texture(p,prefix+slot,File.ReadAllBytes($"office/{prefix}_{suffix}.png"),suffix!="d");
        return Add<Material>(p,prefix+"Material",Kind.Material,w=>{
            w.Write("Custom/Buildings/Building/Default");
            w.Write(maps.Count+2);
            w.Write(0); w.Write("_Color"); w.Write(new Color(1,1,1,1));
            w.Write(1); w.Write("_FloorParams"); w.Write(new Vector4(0,5,4,60));
            foreach (var (slot,map) in maps)
            {
                w.Write(3); w.Write(slot); w.Write(false); w.Write(map);
            }
        });
    }

    static void OfficeProps(PackageWriter w)
    {
        var items=new List<(string prop,string tree,Vector3 pos,float angle)>();
        void Prop(string name,float x,float y,float z,float angle=0)=>items.Add((name,"",new Vector3(x,y,z),angle));
        void Tree(string name,float x,float y,float z)=>items.Add(("",name,new Vector3(x,y,z),0));
        // Unity 坐标系：+Z 为临街正面，-Z 为背街面，Y 为高度。
        // 东前广场标志性市民立钟。
        Prop("streetclock",14.0f,.18f,34.0f);
        foreach (int s in new[]{-1,1})
        {
            // 1) 前水廊与月门下水廊两侧的现代长条混凝土花槽（4.4m 长边顺水廊方向延伸）。
            Prop("Plant Pot 05",s*9.4f,.18f,52.5f);
            Prop("Plant Pot 05",s*9.4f,.18f,36.5f);
            Prop("Plant Pot 05",s*9.4f,.18f,5.5f);
            Prop("Plant Pot 05",s*9.4f,.18f,-15.0f);
            // 2) 面向雕塑池畔与月门镜像水池的休息长椅。
            Prop("High Bench",s*13.5f,.18f,44.5f,s>0?270:90);
            Prop("High Bench",s*13.2f,.18f,-4.5f,s>0?270:90);
            // 3) 东西双翼大堂落客雨棚门前植栽、内侧通廊转角与后庭花钵。
            Prop("Plant Pot 01",s*24.2f,.18f,28.0f);
            Prop("Plant Pot 01",s*44.8f,.18f,28.0f);
            Prop("Plant Pot 03",s*13.2f,.18f,10.5f);
            Prop("Plant Pot 04",s*9.4f,.18f,-35.0f);
            Prop("Plant Pot 04",s*37.5f,20.12f,15.5f);
            // 4) 前广场与三层露台户外休憩桌椅组。
            Prop("Park Tableset 02",s*51.5f,.18f,32.0f);
            Prop("Park Tableset 02",s*26.0f,19.85f,-23.0f);
            // 5) 月门北出入口两侧几何树篱（8.76m 横跨两侧步行边缘）。
            Prop("Hedge 02",s*14.5f,.18f,-29.5f);
            // 6) 四座流线弧形微地形草坪绿岛上的主景乔木与灌木（嵌套入坡峰 1.02m/0.88m 处）。
            Tree("Alder01",s*37.5f,1.02f,53.2f);
            Tree("Large Shrub",s*26.5f,.88f,51.2f);
            Tree("Large Shrub",s*48.5f,.88f,51.2f);
            Tree("Alder01",s*37.5f,1.02f,-53.5f);
            Tree("Large Shrub",s*26.8f,.88f,-51.8f);
            Tree("Large Shrub",s*48.2f,.88f,-51.8f);
            // 7) 东西外侧林荫转角高大乔木 + 二层背侧屋顶花园 + 70 米高空月门天桥生态空中花园。
            Tree("Alder01",s*59.5f,.18f,32.0f);
            Tree("Alder01",s*59.5f,.18f,-35.0f);
            Tree("Tree2variant",s*35.0f,19.85f,-23.0f);
            Tree("Tree2variant",s*11.5f,70.45f,-4.0f);
            Tree("Large Shrub",s*4.5f,70.45f,-4.0f);
            // 8) 现代弧臂市政广场路灯。
            foreach (float x in new[]{11.5f,34.5f,57.5f})
                Prop("Park Streetlight 01",s*x,.18f,61.5f);
            Prop("Park Streetlight 01",s*15.5f,.18f,-16.0f);
            Prop("Park Streetlight 01",s*11.5f,.18f,-60.8f);
        }
        if (items.Count>64) throw new InvalidOperationException("装饰物数量超过游戏 64 上限");
        w.Write(items.Count);
        foreach (var (prop,tree,pos,angle) in items)
        {
            w.Write(prop); w.Write(tree); w.Write(pos); w.Write(angle); w.Write(100); w.Write(true);
        }
    }

    static void WriteOffice(Package p)
    {
        var info=new MeshArea();
        var mesh=Model(p,"main","OfficeMesh",out int tris,info,"office");
        var coarse=Model(p,"lod","OfficeLODMesh",out int lodTris,new MeshArea(),"office");
        var mat=OfficeMaterial(p,Office);
        var far=OfficeMaterial(p,"LOD");
        void Render(PackageWriter w,Asset geometry,Asset material)
        {
            Header(w,typeof(MeshFilter)); w.Write(geometry);
            Header(w,typeof(MeshRenderer)); w.Write(1); w.Write(material);
        }
        var lod=Add<GameObject>(p,"OfficeLOD",Kind.Object,w=>{
            ObjectStart(w,2,BuildingsLayer); Render(w,coarse,far);
        });
        var gen=Add<BuildingInfoGen>(p,Office+"_Gen",Kind.Object,w=>
            Fields<BuildingInfoGen>(w,("m_size",new Vector3(127,260,127)),
                ("m_min",new Vector3(-63.5f,0,-63.5f)),("m_max",new Vector3(63.5f,260,63.5f)),
                ("m_baseArea",new Vector2[]{new(-63.5f,-63.5f),new(-63.5f,63.5f),new(63.5f,63.5f),new(63.5f,-63.5f)}),
                ("m_baseNormals",new Vector2[]{new(-1,0),new(0,1),new(1,0),new(0,-1)}),
                ("m_triangleArea",info.Surface),("m_uvmapArea",info.UV),
                ("m_walkLevel",Array.Empty<float>()),("m_heights",Array.Empty<float>())));
        var obj=Add<GameObject>(p,Office+"_Data",Kind.Object,w=>{
            ObjectStart(w,4,BuildingsLayer); Render(w,mesh,mat);
            Header(w,typeof(BuildingInfo));
            Fields<BuildingInfo>(w,("m_class","Office - Level3"),("m_generatedInfo",gen),
                ("m_lodObject",lod),("m_placementStyle",ItemClass.Placement.Manual),
                ("m_placementMode",BuildingInfo.PlacementMode.Roadside),
                ("m_zoningMode",BuildingInfo.ZoningMode.NotZoning),("m_cellWidth",16),("m_cellLength",16),
                ("m_AssetEditorTemplate",false),("m_flattenTerrain",true),("m_fullPavement",true),("m_useColorVariations",false),
                ("m_Atlas",(Action<PackageWriter>)OfficeAtlas),
                ("m_Thumbnail","thumb"),("m_InfoTooltipThumbnail","tooltip"),("m_paths",(Action<PackageWriter>)(r=>r.Write(0))),
                ("m_props",(Action<PackageWriter>)OfficeProps));
            Header(w,typeof(OfficeBuildingAI)); w.Write(0);
        });
        var photo=Texture(p,Office+"_Snapshot",File.ReadAllBytes("office/snapshot.png"));
        Metadata(p,Office,obj,photo,false,"钱江 · 潮门中心",tris,lodTris);
    }
}
