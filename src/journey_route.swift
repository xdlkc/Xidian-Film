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
label("01:18    /    24 fps    /    1,872 frames",1457,115,15,muted,numeric,0,1)
draw([p(62,141),p(1458,141)],ink,1.6)
let panel=rect(62,169,960,834)
let scale:CGFloat=1.02
func proj(_ x:CGFloat,_ y:CGFloat)->NSPoint {p(413+x*scale,477-y*scale)}
func proj(_ a:[CGFloat])->NSPoint {proj(a[0],a[1])}
NSGraphicsContext.saveGraphicsState()
panel.clip();fill(panel,cream)
let palette=[c(0xede6d7),c(0xd2e2d4),c(0xfdfcf7),white,c(0xb7c7c9),ink]
for l in data.shapes {
 let pts=l.points.map{proj($0)}
 draw(pts,palette[l.layer],l.layer==2 ? 2.4 : l.layer==3 ? 7:0)
}
let curve=path.map{proj($0)}
draw(curve,paper,10.5);draw(curve,red,5.2)
for t in [3,13,23,36,48,57,62,71] {
 let i=t*data.fps,q=curve[i]
 let u=atan2(curve[i+1].y-q.y,curve[i+1].x-q.x)
 func arrow(_ a:CGFloat,_ b:CGFloat)->NSPoint {NSPoint(x:q.x+a*cos(u)-b*sin(u),y:q.y+a*sin(u)+b*cos(u))}
 draw([arrow(10,0),arrow(-6,7.4),arrow(-3,0),arrow(-6,-7.4)],red)
}
for (n,t) in data.times.enumerated(){
 let i=t*data.fps,q=curve[i]
 circle(q,19,white);circle(q,16,brick)
 label(String(n+1),q.x,H-q.y+6,17,white,numeric,0,0.5)
}
for q in [curve.first!,curve.last!] {circle(q,9,white);circle(q,6,red)}
func tag(_ value:String,_ x:CGFloat,_ y:CGFloat,_ col:NSColor=ink,_ size:CGFloat=17) {
 let q=proj(x,y)
 label(value,q.x,H-q.y+size*0.36,size,col,"PingFangSC-Semibold",1,0.5)
}
tag("图书馆",-190,-124,white,21);tag("远望谷",487,-348,white,18)
tag("训练馆",474,-452,white,15);tag("D 楼",-49,0,white,13)
tag("E 楼",141,-52,muted,14);tag("礼仪广场",-152,125,ink,20)
tag("起点",-56,249,red,17);tag("终点",270,-382,red,17)
tag("钟楼",-73,44,ink,17)
let q=proj(-18.8,6)
draw([q,proj(-40,44),proj(-50,44)],ink,1.4)
circle(q,5.5,white);circle(q,3,red)
draw([proj(-105,125),proj(-27,125)],muted,1.2)
let north=CGFloat.pi*(90+27.35)/180
let qn=p(950,240)
circle(qn,40,paper)
func northPt(_ r:CGFloat,_ b:CGFloat=0)->NSPoint {NSPoint(x:qn.x+r*cos(north)-b*sin(north),y:qn.y+r*sin(north)+b*cos(north))}
draw([northPt(23),northPt(-14,8),northPt(-7,0),northPt(-14,-8)],ink)
label("N",935,215,13,ink,numeric,0,0.5)
fill(rect(79,938,241,48),paper)
draw([p(94,956),p(196,956)],ink,2);for x in [94,145,196] {draw([p(CGFloat(x),951),p(CGFloat(x),959)],ink,1.5)}
label("100 m",145,977,13,ink,numeric,0,0.5)
draw([p(215,959),p(244,959)],red,4)
label("航线",257,965,15,ink)
NSGraphicsContext.restoreGraphicsState()
for (n,t) in data.times.enumerated() {
 let y=169+CGFloat(n)*214
 let img=NSImage(contentsOf:folder.appendingPathComponent("\(t).png"))!
 img.draw(in:rect(1058,y,400,170))
 label(String(format:"0%d",n+1),1059,y+194,17,red,numeric,0)
 label(["礼仪广场与钟楼","图书馆圆厅","回望校园主轴","远望谷体育馆"][n],1099,y+194,17,ink,"PingFangSC-Semibold",1.1)
 label(String(format:"%02d:%02d",t/60,t%60),1458,y+194,16,muted,numeric,0,1)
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
for t in [0,12,24,36,48,60,72,78] {
 let x=262+1196*CGFloat(t)/78
 label(String(format:"%02d:%02d",t/60,t%60),x,1154,13,muted,numeric,0,t==78 ? 1:0.5)
}
label("三维场景中的虚拟机位，建筑为近似复原。",62,1203,14,muted)
label("Map data © OpenStreetMap contributors   /   openstreetmap.org/copyright",1458,1203,14,muted,"Helvetica",0,1)
try bmp.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[2]))
