using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using ColossalFramework;
using ColossalFramework.Math;
using UnityEngine;

namespace Yanan109
{
    internal sealed class Link
    {
        internal Vector3 A, B, Start, End;
        internal string Id, Type;

        static float F(string x) => float.Parse(x, CultureInfo.InvariantCulture);
        internal static List<Link> Read()
        {
            var result = new List<Link>();
            using (var file = new StreamReader(typeof(Link).Assembly.GetManifestResourceStream("Yanan.txt")))
            {
                string row;
                while ((row = file.ReadLine()) != null)
                {
                    var p = row.Split(' ');
                    result.Add(new Link {
                        Id=p[0], Type=p[1],
                        A=new Vector3(F(p[2]),F(p[3]),F(p[4])), B=new Vector3(F(p[5]),F(p[6]),F(p[7])),
                        Start=new Vector3(F(p[8]),0,F(p[9])), End=new Vector3(-F(p[10]),0,-F(p[11]))
                    });
                }
            }
            return result;
        }
    }

    internal sealed class Plan
    {
        internal readonly List<Link> Links;
        internal readonly Vector3 Center;
        internal readonly Quaternion Rotation;
        internal readonly Dictionary<string, NetInfo> Prefabs = new Dictionary<string, NetInfo>();
        internal Vector3 Point(Vector3 local) => Center + Rotation * local;
        internal Plan(List<Link> links,Vector3 center,Quaternion rotation)
        {
            Links=links;
            Center=center;
            Rotation=rotation;
        }

        static NetInfo Road(bool elevated, params string[] names)
        {
            foreach (string name in names)
            {
                var info=PrefabCollection<NetInfo>.FindLoaded(name);
                if (info == null || !(info.m_netAI is RoadAI)) continue;
                if (elevated) info=((RoadAI)info.m_netAI).m_elevatedInfo;
                if (info != null && info.m_hasForwardVehicleLanes != info.m_hasBackwardVehicleLanes)
                    return info;
            }
            throw new InvalidOperationException("缺少单向道路或其高架版本 " + names[0]);
        }

        static void CheckLand(Vector3 p,float height)
        {
            if (Singleton<GameAreaManager>.instance.PointOutOfArea(p,12))
                throw new InvalidOperationException("道路超出已解锁区域");
            var terrain=Singleton<TerrainManager>.instance;
            float ground=terrain.SampleRawHeightSmooth(p);
            if (terrain.SampleRawHeightSmoothWithWater(p,false,0)>ground+.15f)
                throw new InvalidOperationException("范围内有水面");
            if (Math.Abs(ground-height)>.7f)
                throw new InvalidOperationException("请先整平用地，允许相对柱心高差 0.7 米");
        }

        void CheckStrip(Vector3 a,Vector3 b,float width)
        {
            Vector3 along=(b-a).normalized;
            along.y=0;
            along.Normalize();
            var across=new Vector3(-along.z,0,along.x)*width;
            a-=along*width;
            b+=along*width;
            var quad=Quad2.XZ(a-across,b-across,b+across,a+across);
            float low=Center.y-4,high=Center.y+42;
            var layer=ItemClass.Layer.Default | ItemClass.Layer.PublicTransport;
            var collision=ItemClass.CollisionType.Terrain | ItemClass.CollisionType.Elevated;
            if (Singleton<NetManager>.instance.OverlapQuad(quad,low,high,collision,layer,0,0,0) ||
                Singleton<BuildingManager>.instance.OverlapQuad(quad,low,high,collision,layer,0,0,0))
                throw new InvalidOperationException("与现有道路或建筑冲突，请移至空地");
            int count=(int)Math.Ceiling(Vector3.Distance(a,b)/8);
            for (int j=0;j<=count;j++)
            {
                Vector3 p=Vector3.Lerp(a,b,j/(float)count);
                CheckLand(p,Center.y);
                CheckLand(p+across,Center.y);
                CheckLand(p-across,Center.y);
            }
        }

        internal void Check()
        {
            var sim=Singleton<SimulationManager>.instance;
            if (sim.m_metaData.m_invertTraffic==SimulationMetaData.MetaBool.True)
                throw new InvalidOperationException("当前仅支持右侧通行地图");
            Prefabs["G"]=Road(false,"Oneway Road","One-Way Road","Basic Road One-Way");
            Prefabs["H"]=Road(true,"Highway");
            Prefabs["R"]=Road(true,"HighwayRamp","Highway Ramp");
            CheckStrip(Center,Center+Vector3.right,8);
            foreach (Link link in Links)
                CheckStrip(Point(link.A),Point(link.B),Prefabs[link.Type].m_halfWidth+5);
        }
    }
}
