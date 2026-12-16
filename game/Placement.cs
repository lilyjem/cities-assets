using System;
using System.Collections.Generic;
using ColossalFramework;
using UnityEngine;

namespace Yanan109
{
    // 仅在模拟线程访问。只登记本次新建项，不拆分或吸附旧路。
    internal sealed class Placement
    {
        readonly Dictionary<Vector3,ushort> ids=new Dictionary<Vector3,ushort>();
        readonly Dictionary<ushort,NetNode> nodes=new Dictionary<ushort,NetNode>();
        readonly Dictionary<ushort,NetSegment> segments=new Dictionary<ushort,NetSegment>();
        readonly NetManager net=Singleton<NetManager>.instance;
        readonly SimulationManager sim=Singleton<SimulationManager>.instance;

        ushort Node(Plan plan,Vector3 local,NetInfo info)
        {
            ushort id;
            if (ids.TryGetValue(local,out id)) return id;
            uint build=sim.m_currentBuildIndex++;
            Vector3 p=plan.Point(local);
            float terrain=Singleton<TerrainManager>.instance.SampleRawHeightSmooth(p);
            if (local.y==0) p.y=terrain;
            id=0;
            try
            {
                if (!net.CreateNode(out id,ref sim.m_randomizer,info,p,build) || id==0)
                    throw new InvalidOperationException("无法创建节点");
                if (local.y>0) net.m_nodes.m_buffer[id].m_elevation=(byte)Math.Round(p.y-terrain);
                else net.m_nodes.m_buffer[id].m_flags|=NetNode.Flags.OnGround;
                ids.Add(local,id);
                return id;
            }
            finally
            {
                if (id!=0 && net.m_nodes.m_buffer[id].m_buildIndex==build)
                    nodes[id]=net.m_nodes.m_buffer[id];
            }
        }

        internal void Build(Plan plan)
        {
            plan.Check();
            try
            {
                foreach (Link l in plan.Links)
                {
                    if (!net.CheckLimits()) throw new InvalidOperationException("路网容量不足");
                    NetInfo info=plan.Prefabs[l.Type];
                    ushort a=Node(plan,l.A,info),b=Node(plan,l.B,info),id=0;
                    uint build=sim.m_currentBuildIndex++;
                    try
                    {
                        if (!net.CreateSegment(out id,ref sim.m_randomizer,info,a,b,plan.Rotation*l.Start,
                            plan.Rotation*l.End,build,0,info.m_hasBackwardVehicleLanes) || id==0)
                            throw new InvalidOperationException("创建路段失败 "+l.Id);
                    }
                    finally
                    {
                        if (id!=0 && net.m_segments.m_buffer[id].m_buildIndex==build)
                            segments[id]=net.m_segments.m_buffer[id];
                    }
                }
                foreach (ushort id in ids.Values) nodes[id]=net.m_nodes.m_buffer[id];
                foreach (ushort id in new List<ushort>(segments.Keys)) segments[id]=net.m_segments.m_buffer[id];
            }
            catch
            {
                Remove(false);
                throw;
            }
        }

        internal Anchor Marker(Plan plan)
        {
            var link=plan.Links.Find(l=>l.Id=="GA");
            ushort id=ids[link.A];
            return new Anchor { Center=plan.Center, Rotation=plan.Rotation, Id=id,
                Build=nodes[id].m_buildIndex, Point=nodes[id].m_position };
        }

        bool Unchanged()
        {
            foreach (var pair in nodes)
            {
                NetNode n=net.m_nodes.m_buffer[pair.Key],old=pair.Value;
                if ((n.m_flags & NetNode.Flags.Created)==0 || n.m_buildIndex!=old.m_buildIndex ||
                    n.m_position!=old.m_position || n.m_infoIndex!=old.m_infoIndex ||
                    n.CountSegments()!=old.CountSegments()) return false;
            }
            foreach (var pair in segments)
            {
                NetSegment s=net.m_segments.m_buffer[pair.Key],old=pair.Value;
                if ((s.m_flags & NetSegment.Flags.Created)==0 || s.m_buildIndex!=old.m_buildIndex ||
                    s.m_modifiedIndex!=old.m_modifiedIndex || s.m_startNode!=old.m_startNode ||
                    s.m_endNode!=old.m_endNode || s.m_infoIndex!=old.m_infoIndex ||
                    s.m_startDirection!=old.m_startDirection || s.m_endDirection!=old.m_endDirection ||
                    ((s.m_flags ^ old.m_flags) & NetSegment.Flags.Invert)!=0) return false;
            }
            return true;
        }

        internal void Remove(bool undo)
        {
            if (undo && !Unchanged()) throw new InvalidOperationException("路网已改变，为保护现有道路取消撤销");
            bool failed=false;
            foreach (var pair in segments)
            {
                var s=net.m_segments.m_buffer[pair.Key];
                if (s.m_buildIndex!=pair.Value.m_buildIndex || (s.m_flags & NetSegment.Flags.Created)==0) continue;
                try { net.ReleaseSegment(pair.Key,true); }
                catch (Exception e) { Debug.LogException(e); failed=true; }
            }
            foreach (var pair in nodes)
            {
                var n=net.m_nodes.m_buffer[pair.Key];
                if (n.m_buildIndex!=pair.Value.m_buildIndex || (n.m_flags & NetNode.Flags.Created)==0) continue;
                if (n.CountSegments()!=0) { failed=true; continue; }
                try { net.ReleaseNode(pair.Key); }
                catch (Exception e) { Debug.LogException(e); failed=true; }
            }
            if (failed) throw new InvalidOperationException("未能清理全部道路，请检查现场或读回测试前存档");
        }
    }
}
