using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.Loader;

// 使用本地一代程序集检查编译后的入口和内嵌数据，不启动模拟器。
AssemblyLoadContext.Default.Resolving += (context,name) => {
    var path=Path.GetFullPath(Path.Combine(args[0],name.Name+".dll"));
    return File.Exists(path) ? context.LoadFromAssemblyPath(path) : null;
};
var mod=Assembly.LoadFrom(Path.GetFullPath(args[1]));
var types=mod.GetTypes();
foreach (var role in new[]{"IUserMod","ILoadingExtension","ISerializableDataExtension"})
    if (!types.Any(t=>t.IsPublic && t.GetInterfaces().Any(i=>i.FullName=="ICities."+role)))
        throw new Exception("找不到入口 "+role);
var type=mod.GetType("Yanan109.Link",true);
var links=(IList)type.GetMethod("Read",BindingFlags.Static|BindingFlags.NonPublic).Invoke(null,null);
var nodes=new HashSet<string>();
foreach (var link in links)
{
    foreach (string field in new[]{"A","B"})
    {
        var point=type.GetField(field,BindingFlags.Instance|BindingFlags.NonPublic).GetValue(link);
        nodes.Add(string.Join(",",new[]{"x","y","z"}.Select(k=>point.GetType().GetField(k).GetValue(point))));
    }
}
Console.WriteLine($"程序集入口与路网读取通过，共读取 {nodes.Count} 个节点、{links.Count} 段道路");
if (links.Count!=318 || nodes.Count!=314) throw new Exception("内嵌线位不完整");
