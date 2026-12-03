// Builds assets/atlas-demo-dark.gif and assets/atlas-demo-light.gif: the left half of the featured
// card. The video's frames get rounded left corners and the card's pink border on top, left and
// bottom, so the GIF and assets/card-featured.svg read as one long card. The corners are filled
// with GitHub's page colour (dark / light) instead of being transparent: GIF transparency makes
// the file almost twice as big. The README picks the right one with <picture>.
// Usage (macOS): swift tools/build_featured_gif.swift <video.mp4> <out-prefix> [fps width start end]
//   e.g.  swift tools/build_featured_gif.swift demo.mp4 assets/atlas-demo
import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let input = URL(fileURLWithPath: args[1])
let prefix = args[2]
let themes: [(String, CGColor)] = [
  ("dark", CGColor(red: 0x0d / 255, green: 0x11 / 255, blue: 0x17 / 255, alpha: 1)),
  ("light", CGColor(red: 1, green: 1, blue: 1, alpha: 1)),
]
let fps = args.count > 3 ? Double(args[3])! : 7
let width = args.count > 4 ? Double(args[4])! : 480
let start = args.count > 5 ? Double(args[5])! : 4.5
let endArg = args.count > 6 ? Double(args[6])! : 23

// Same geometry as the card: 600 x 402 with rx 22, scaled to the GIF's width.
let scale = width / 600
let radius = 22 * scale
let pink = CGColor(red: 0xf9 / 255, green: 0xa8 / 255, blue: 0xd4 / 255, alpha: 0.45)

let asset = AVURLAsset(url: input)
let duration = try await asset.load(.duration).seconds
let end = min(endArg, duration)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
gen.maximumSize = CGSize(width: width, height: width * 4)

let count = Int(((end - start) * fps).rounded(.down))
let dests = themes.map { theme -> CGImageDestination in
  let url = URL(fileURLWithPath: "\(prefix)-\(theme.0).gif")
  guard let d = CGImageDestinationCreateWithURL(url as CFURL, UTType.gif.identifier as CFString, count, nil) else { fatalError("cannot create gif") }
  CGImageDestinationSetProperties(d, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary)
  return d
}
let frameProps = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFUnclampedDelayTime: 1.0 / fps, kCGImagePropertyGIFDelayTime: 1.0 / fps]] as CFDictionary

/// Rounded on the left, square on the right (where the card continues).
func leftRounded(_ r: CGRect, _ rad: CGFloat) -> CGPath {
  let p = CGMutablePath()
  p.move(to: CGPoint(x: r.maxX, y: r.minY))
  p.addLine(to: CGPoint(x: r.minX + rad, y: r.minY))
  p.addArc(tangent1End: CGPoint(x: r.minX, y: r.minY), tangent2End: CGPoint(x: r.minX, y: r.minY + rad), radius: rad)
  p.addLine(to: CGPoint(x: r.minX, y: r.maxY - rad))
  p.addArc(tangent1End: CGPoint(x: r.minX, y: r.maxY), tangent2End: CGPoint(x: r.minX + rad, y: r.maxY), radius: rad)
  p.addLine(to: CGPoint(x: r.maxX, y: r.maxY))
  return p
}

for i in 0..<count {
  let t = CMTime(seconds: start + Double(i) / fps, preferredTimescale: 600)
  let (frame, _) = try await gen.image(at: t)
  let w = frame.width, h = frame.height
  for (k, theme) in themes.enumerated() {
  let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                      space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
  let rect = CGRect(x: 0, y: 0, width: w, height: h)
  ctx.setFillColor(theme.1); ctx.fill(rect)
  let shape = leftRounded(rect, radius)
  ctx.saveGState()
  ctx.addPath(shape); ctx.addLine(to: CGPoint(x: rect.maxX, y: rect.minY)); ctx.closePath(); ctx.clip()
  ctx.draw(frame, in: rect)
  ctx.restoreGState()
  // border: top, left and bottom edge, drawn half a pixel inside
  ctx.setStrokeColor(pink); ctx.setLineWidth(1)
  ctx.addPath(leftRounded(rect.insetBy(dx: 0.5, dy: 0.5), radius - 0.5)); ctx.strokePath()
  CGImageDestinationAddImage(dests[k], ctx.makeImage()!, frameProps)
  }
}
for d in dests { guard CGImageDestinationFinalize(d) else { fatalError("cannot write gif") } }
print("frames: \(count), seconds: \(end - start)")
