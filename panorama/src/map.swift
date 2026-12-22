import Cocoa
struct Shape:Decodable { let layer:Int; let points:[[CGFloat]] }
struct Track:Decodable { let route:[[CGFloat]]; let shapes:[Shape]; let times:[Int]; let fps:Int }
let folder=URL(fileURLWithPath:CommandLine.arguments[1])
let data=try JSONDecoder().decode(Track.self,from:Data(contentsOf:folder.appendingPathComponent("data.json")))
let path=data.route
let w=1520,h=1240
let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w*2,pixelsHigh:h*2,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
let ctx=NSGraphicsContext(bitmapImageRep:bmp)!
NSGraphicsContext.current=ctx
ctx.cgContext.scaleBy(x:2,y:2)
let H=CGFloat(h)
func c(_ rgb:Int)->NSColor {
 NSColor(srgbRed:CGFloat(rgb>>16)/255,green:CGFloat((rgb>>8)&255)/255,blue:CGFloat(rgb&255)/255,alpha:1)
}
let paper=c(0xfaf9f4),ink=c(0x163346),muted=c(0x536c74),red=c(0xb93524),brick=c(0xbf432c),sea=c(0x286352)
let white=c(0xffffff),cream=c(0xeceee7)
func p(_ x:CGFloat,_ y:CGFloat)->NSPoint {NSPoint(x:x,y:H-y)}
func rect(_ x:CGFloat,_ y:CGFloat,_ a:CGFloat,_ b:CGFloat)->NSRect {NSRect(x:x,y:H-y-b,width:a,height:b)}
func fill(_ r:NSRect,_ col:NSColor) {col.setFill();r.fill()}
func label(_ value:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ col:NSColor,_ type:String="PingFangSC-Medium",_ kern:CGFloat=0,_ base:CGFloat=0){
 let face=NSFont(name:type,size:size) ?? NSFont.systemFont(ofSize:size)
 let s=NSAttributedString(string:value,attributes:[.font:face,.foregroundColor:col,.kern:kern])
 s.draw(at:p(x-(s.size().width-kern)*base,y-face.descender))
}
func circle(_ q:NSPoint,_ r:CGFloat,_ col:NSColor) {
 col.setFill();NSBezierPath(ovalIn:NSRect(x:q.x-r,y:q.y-r,width:r*2,height:r*2)).fill()
}
func draw(_ points:[NSPoint],_ col:NSColor,_ width:CGFloat=0){
 let a=NSBezierPath()
 a.move(to:points[0]);for q in points.dropFirst(){a.line(to:q)}
 if width>0 {a.lineJoinStyle = .round;a.lineCapStyle = .round;a.lineWidth=width;col.setStroke();a.stroke()}
 else{a.close();col.setFill();a.fill()}
}
let numeric="Menlo-Bold",song="STSongti-SC-Bold",english="Baskerville-SemiBold"
fill(rect(0,0,1520,1240),paper)
label("西安电子科技大学南校区",60,70,38,ink,song,3)
label("长安光影    /    一镜漫游",63,115,21,red,"PingFangSC-Medium",2.5)
label("XIDIAN  UNIVERSITY",1457,67,22,ink,english,3,1)
label("06:36    /    24 fps    /    9,504 frames",1457,115,15,muted,numeric,0,1)
draw([p(62,141),p(1458,141)],ink,1.6)
let panel=rect(62,169,960,834)
let scale:CGFloat=0.60
func proj(_ x:CGFloat,_ y:CGFloat)->NSPoint {p(581+x*scale,605-y*scale)}
func proj(_ a:[CGFloat])->NSPoint {proj(a[0],a[1])}
NSGraphicsContext.saveGraphicsState()
panel.clip();fill(panel,cream)
let palette=[c(0xede6d7),c(0xd2e2d4),c(0xfdfcf7),white,c(0xb7c7c9),ink,c(0x9acbd1)]
for l in data.shapes {
 let pts=l.points.map{proj($0)}
 draw(pts,palette[l.layer],l.layer==2 ? 2.4 : l.layer==3 ? 7:0)
}
let curve=path.map{proj($0)}
draw(curve,paper,10.5);draw(curve,red,5.2)
for t in [35,55,69,86,93,110,122,144,167,189,204,214,246,262,276,288,300,315,329,342,359,373,394] {
 let i=t*data.fps,q=curve[i]
 let u=atan2(curve[i+1].y-q.y,curve[i+1].x-q.x)
 func arrow(_ a:CGFloat,_ b:CGFloat)->NSPoint {NSPoint(x:q.x+a*cos(u)-b*sin(u),y:q.y+a*sin(u)+b*cos(u))}
 draw([arrow(10,0),arrow(-6,7.4),arrow(-3,0),arrow(-6,-7.4)],red)
}
for (n,t) in data.times.enumerated(){
 let i=t*data.fps,q=curve[i]
 circle(q,17,white);circle(q,14,brick)
 label(String(n+1),q.x,H-q.y+5,15,white,numeric,0,0.5)
}
for q in [curve.first!,curve.last!] {circle(q,9,white);circle(q,6,red)}
func tag(_ value:String,_ x:CGFloat,_ y:CGFloat,_ col:NSColor=ink,_ size:CGFloat=17) {
 let q=proj(x,y)
 label(value,q.x,H-q.y+size*0.36,size,col,"PingFangSC-Semibold",1,0.5)
}
tag("图书馆",-190,-124,white,20);tag("远望谷",482,-348,white,17)
tag("训练馆",474,-452,white,14);tag("D 楼",39,-1,white,12)
tag("网安大楼",174,-297,white,16);tag("行政楼",425,-157,white,15)
tag("工程训练中心",184,89,ink,14);tag("信远楼",357,241,ink,16)
tag("礼仪广场",-158,128,ink,18)
tag("东门起点",606,-146,red,16);tag("终点",265,-456,red,16)
tag("北门",0,592,red,17);tag("西门",-788,151,red,16)
tag("FAST",-321,-240,ink,13)
tag("南操场",-672,-308,ink,14);tag("北操场",-658,355,ink,15)
tag("游泳场",-651,94,ink,14)
tag("人工湖",-450,-96,ink,15);tag("活动中心",-640,-95,ink,13)
tag("海棠",-172,393,ink,18);tag("竹园",172,398,ink,18)
tag("丁香",-163,-390,ink,18)
tag("钟楼",-85,50,ink,17)
let q=proj(-18.8,6)
draw([q,proj(-40,50),proj(-55,50)],ink,1.4)
circle(q,5.5,white);circle(q,3,red)
draw([proj(-105,128),proj(-27,128)],muted,1.2)
let north=CGFloat.pi*(90+27.35)/180
let qn=p(950,240)
circle(qn,40,paper)
func northPt(_ r:CGFloat,_ b:CGFloat=0)->NSPoint {NSPoint(x:qn.x+r*cos(north)-b*sin(north),y:qn.y+r*sin(north)+b*cos(north))}
draw([northPt(23),northPt(-14,8),northPt(-7,0),northPt(-14,-8)],ink)
label("N",935,215,13,ink,numeric,0,0.5)
fill(rect(79,938,214,48),paper)
draw([p(100,956),p(160,956)],ink,2);for x in [100,130,160] {draw([p(CGFloat(x),951),p(CGFloat(x),959)],ink,1.5)}
label("100 m",130,977,13,ink,numeric,0,0.5)
draw([p(188,959),p(217,959)],red,4)
label("航线",230,965,15,ink)
NSGraphicsContext.restoreGraphicsState()
for (n,t) in data.times.enumerated() {
 let y=169+CGFloat(n)*143
 let img=NSImage(contentsOf:folder.appendingPathComponent("\(t).png"))!
 img.draw(in:rect(1054,y,270,114.75))
 label(String(format:"0%d",n+1),1341,y+22,18,red,numeric)
 let captions=[["东门","校名石"],["校园主轴","钟楼"],["图书馆","玻璃圆厅"],["FAST","模型试验场"],["大学生","活动中心"],["远望谷","体育馆"]]
 label(captions[n][0],1340,y+53,18,ink,"PingFangSC-Semibold",1.1)
 label(captions[n][1],1340,y+77,18,ink,"PingFangSC-Semibold",1.1)
 label(String(format:"%02d:%02d",t/60,t%60),1340,y+109,16,muted,numeric)
}
draw([p(62,1029),p(1458,1029)],ink,1.3)
label("机位高度",62,1084,21,ink,"PingFangSC-Semibold",1)
let minZ=path.map{$0[2]}.min()!,maxZ=path.map{$0[2]}.max()!
label(String(format:"%.1f – %.1f m",minZ,maxZ),62,1113,14,muted,numeric)
let zline=path.enumerated().map{(i,v) in p(262+1196*CGFloat(i)/CGFloat(path.count-1),1132-v[2]*0.7)}
draw([p(262,1132)]+zline+[p(1458,1132)],c(0xe3ece2))
draw(zline,sea,2.2)
for t in data.times {
 let q=zline[t*data.fps]
 draw([q,p(q.x,1132)],muted,0.65);circle(q,4.2,red)
}
for t in [0,45,90,135,180,225,270,315,360,396] {
 let x=262+1196*CGFloat(t)/396
 label(String(format:"%02d:%02d",t/60,t%60),x,1154,13,muted,numeric,0,t==396 ? 1:0.5)
}
label("三维场景中的虚拟机位，建筑为近似复原。",62,1203,14,muted)
label("Map data © OpenStreetMap contributors   /   openstreetmap.org/copyright",1458,1203,14,muted,"Helvetica",0,1)
try bmp.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[2]))
