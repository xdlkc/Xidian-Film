import Cocoa
import Foundation

// Two typeset transparent plates. Canvas coordinates run downwards from top left.
func title(_ title:String, font face:String, size:CGFloat, tracking:CGFloat, at x:CGFloat, baseline:CGFloat, centered:Bool=false, color:NSColor, scale:CGFloat) {
    guard let font=NSFont(name:face,size:size*scale) else { fatalError(face) }
    let style:[NSAttributedString.Key:Any]=[.font:font, .kern:tracking*scale,.foregroundColor:color]
    let str=NSAttributedString(string:title,attributes:style)
    let xx=x*scale-(centered ? (str.size().width - tracking*scale)*0.5 : 0)
    str.draw(at:NSPoint(x:xx,y:(816-baseline)*scale+font.descender))
}
func plate(_ name:String,_ scale:CGFloat=1) {
    let width:Int=Int(1920*scale),height:Int=Int(816*scale)
    guard let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:width,pixelsHigh:height,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0),let context=NSGraphicsContext(bitmapImageRep:bmp) else {fatalError()}
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current=context
    NSColor.clear.setFill()
    NSRect(x:0,y:0,width:width,height:height).fill()
    let ink=NSColor(srgbRed:0.065,green:0.146,blue:0.2,alpha:1)
    let warm=NSColor(srgbRed:0.985,green:0.957,blue:0.88,alpha:1)
    if name=="opening" {
        title("西安电子科技大学",font:"STSongti-SC-Bold",size:54,tracking:6,at:93,baseline:103,color:ink,scale:scale)
        title("南校区",font:"HiraginoSansGB-W6",size:21,tracking:5,at:96,baseline:149,color:ink,scale:scale)
        title("XIDIAN UNIVERSITY",font:"Baskerville-SemiBold",size:21,tracking:3.7,at:209,baseline:149,color:ink,scale:scale)
        NSColor(srgbRed:0.68,green:0.119,blue:0.082,alpha:1).setFill()
        NSRect(x:186*scale,y:(816-148)*scale,width:3*scale,height:18*scale).fill()
    } else {
        title("长安光影",font:"STSongti-SC-Regular",size:86,tracking:23,at:960,baseline:411,centered:true,color:warm,scale:scale)
        title("西安电子科技大学  ·  南校区",font:"STSongti-SC-Regular",size:27,tracking:6,at:960,baseline:481,centered:true,color:warm,scale:scale)
        title("地图数据  © OpenStreetMap 贡献者   ·   openstreetmap.org/copyright",font:"HiraginoSansGB-W3",size:17,tracking:0.28,at:960,baseline:764,centered:true,color:warm.withAlphaComponent(0.84),scale:scale)
    }
    NSGraphicsContext.restoreGraphicsState()
    let url=URL(fileURLWithPath:"build/"+name+(scale > 1 ? "2x" : "")+".png")
    try! bmp.representation(using:.png,properties:[:])!.write(to:url)
}
plate("opening",CommandLine.arguments.contains("--poster") ? 2 : 1)
plate("close")
