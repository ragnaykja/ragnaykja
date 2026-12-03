// Builds the brand images used outside GitHub (e.g. Foundry VTT package pages),
// where sites strip CSS: a round avatar with a soft pink ring and the trail's paw print.
// Usage (macOS): swift tools/build_brand.swift <avatar image> brand
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
import Foundation

let pink = CGColor(red: 0xf9/255.0, green: 0xa8/255.0, blue: 0xd4/255.0, alpha: 1)   // #f9a8d4 soft pink
let space = CGColorSpaceCreateDeviceRGB()
func context(_ w: Int, _ h: Int) -> CGContext {
  CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
}
func save(_ ctx: CGContext, _ path: String) {
  let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)!
  CGImageDestinationAddImage(dest, ctx.makeImage()!, nil); CGImageDestinationFinalize(dest)
}
let out = CommandLine.arguments[2]

// Round avatar: soft pink ring with a soft glow, transparent outside.
do {
  let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: CommandLine.arguments[1]) as CFURL, nil)!
  let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
  let size = 240, ring: CGFloat = 8, glow: CGFloat = 18
  let ctx = context(size, size)
  let c = CGFloat(size) / 2, outer = c - glow
  ctx.saveGState()
  ctx.setShadow(offset: .zero, blur: glow, color: pink.copy(alpha: 0.9))
  ctx.setFillColor(pink)
  ctx.fillEllipse(in: CGRect(x: c - outer, y: c - outer, width: outer * 2, height: outer * 2))
  ctx.restoreGState()
  let inner = outer - ring
  let rect = CGRect(x: c - inner, y: c - inner, width: inner * 2, height: inner * 2)
  ctx.saveGState(); ctx.addEllipse(in: rect); ctx.clip()
  ctx.interpolationQuality = .high; ctx.draw(img, in: rect)
  ctx.restoreGState()
  save(ctx, "\(out)/avatar.png")
}

// The paw print from tools/build_assets.py (PAW symbol, viewBox -20 -20 40 40, toes up).
let PAW = "M0 0.6 C2.6 0.6 5.2 3.4 8.4 7.6 C11.4 11.4 11.6 15.6 8.2 16.8 C5.6 17.7 3.2 15.9 0 15.9 C-3.2 15.9 -5.6 17.7 -8.2 16.8 C-11.6 15.6 -11.4 11.4 -8.4 7.6 C-5.2 3.4 -2.6 0.6 0 0.6Z M-9.53 -5.00 L-9.06 -3.69 L-8.79 -2.34 L-8.70 -1.07 L-8.77 0.01 L-9.02 0.85 L-9.46 1.42 L-10.12 1.71 L-10.99 1.75 L-12.06 1.56 L-13.27 1.16 L-14.51 0.57 L-15.67 -0.20 L-16.38 -1.32 L-16.83 -2.53 L-16.99 -3.74 L-16.86 -4.88 L-16.43 -5.86 L-15.74 -6.62 L-14.84 -7.10 L-13.78 -7.28 L-12.65 -7.14 L-11.51 -6.69 L-10.44 -5.96Z M-0.89 -11.27 L-1.06 -9.76 L-1.43 -8.30 L-1.93 -7.00 L-2.51 -5.97 L-3.14 -5.27 L-3.84 -4.92 L-4.61 -4.95 L-5.48 -5.34 L-6.42 -6.05 L-7.41 -7.03 L-8.34 -8.21 L-9.11 -9.53 L-9.27 -10.97 L-9.14 -12.38 L-8.73 -13.66 L-8.06 -14.71 L-7.19 -15.46 L-6.16 -15.88 L-5.06 -15.92 L-3.95 -15.58 L-2.92 -14.89 L-2.02 -13.90 L-1.33 -12.66Z M9.11 -9.53 L8.34 -8.21 L7.41 -7.03 L6.42 -6.05 L5.48 -5.34 L4.61 -4.95 L3.84 -4.92 L3.14 -5.27 L2.51 -5.97 L1.93 -7.00 L1.43 -8.30 L1.06 -9.76 L0.89 -11.27 L1.33 -12.66 L2.02 -13.90 L2.92 -14.89 L3.95 -15.58 L5.06 -15.92 L6.16 -15.88 L7.19 -15.46 L8.06 -14.71 L8.73 -13.66 L9.14 -12.38 L9.27 -10.97Z M15.67 -0.20 L14.51 0.57 L13.27 1.16 L12.06 1.56 L10.99 1.75 L10.12 1.71 L9.46 1.42 L9.02 0.85 L8.77 0.01 L8.70 -1.07 L8.79 -2.34 L9.06 -3.69 L9.53 -5.00 L10.44 -5.96 L11.51 -6.69 L12.65 -7.14 L13.78 -7.28 L14.84 -7.10 L15.74 -6.62 L16.43 -5.86 L16.86 -4.88 L16.99 -3.74 L16.83 -2.53 L16.38 -1.32Z"
func svgPath(_ d: String) -> CGPath {
  let path = CGMutablePath()
  var tokens: [String] = []
  var cur = ""
  for ch in d {
    if ch.isLetter { if !cur.isEmpty { tokens.append(cur); cur = "" }; tokens.append(String(ch)) }
    else if ch == " " || ch == "," { if !cur.isEmpty { tokens.append(cur); cur = "" } }
    else { cur.append(ch) }
  }
  if !cur.isEmpty { tokens.append(cur) }
  var i = 0, cmd = ""
  func num() -> CGFloat { defer { i += 1 }; return CGFloat(Double(tokens[i])!) }
  func pt() -> CGPoint { CGPoint(x: num(), y: num()) }
  while i < tokens.count {
    if tokens[i].first!.isLetter { cmd = tokens[i]; i += 1; if cmd == "Z" { path.closeSubpath(); continue } }
    switch cmd {
    case "M": path.move(to: pt()); cmd = "L"
    case "L": path.addLine(to: pt())
    case "C": let a = pt(), b = pt(), e = pt(); path.addCurve(to: e, control1: a, control2: b)
    default: fatalError("unsupported path command \(cmd)")
    }
  }
  return path
}
do {
  let s = 128
  let ctx = context(s, s)
  ctx.translateBy(x: 0, y: CGFloat(s)); ctx.scaleBy(x: 1, y: -1)        // SVG y-down
  ctx.translateBy(x: CGFloat(s) / 2, y: CGFloat(s) / 2); ctx.scaleBy(x: CGFloat(s) / 36, y: CGFloat(s) / 36)
  ctx.setFillColor(pink); ctx.addPath(svgPath(PAW)); ctx.fillPath()
  save(ctx, "\(out)/paw.png")
}
