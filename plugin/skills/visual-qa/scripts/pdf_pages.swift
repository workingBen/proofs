// Draws each page of a PDF to a PNG with macOS PDFKit, for print.cjs when poppler's pdftoppm
// is not installed (a stock Mac has Swift and PDFKit but no pdftoppm).
// usage: swift pdf_pages.swift in.pdf outdir prefix dpi
// Writes <outdir>/<prefix>-p-01.png, -p-02.png, ... on a white background and prints "pages N".
import AppKit
import PDFKit

let a = CommandLine.arguments
guard a.count == 5, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else {
  FileHandle.standardError.write("usage: swift pdf_pages.swift in.pdf outdir prefix dpi\n".data(using: .utf8)!)
  exit(1)
}
let out = a[2], prefix = a[3], dpi = CGFloat(Double(a[4]) ?? 100)
let scale = dpi / 72
for i in 0..<doc.pageCount {
  guard let page = doc.page(at: i) else { continue }
  let box = page.bounds(for: .mediaBox)
  let w = Int((box.width * scale).rounded()), h = Int((box.height * scale).rounded())
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8,
                             samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                             bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  let ctx = NSGraphicsContext(bitmapImageRep: rep)!
  NSGraphicsContext.current = ctx
  ctx.cgContext.setFillColor(NSColor.white.cgColor)
  ctx.cgContext.fill(CGRect(x: 0, y: 0, width: w, height: h))
  ctx.cgContext.scaleBy(x: scale, y: scale)
  page.draw(with: .mediaBox, to: ctx.cgContext)
  NSGraphicsContext.restoreGraphicsState()
  let png = rep.representation(using: .png, properties: [:])!
  try! png.write(to: URL(fileURLWithPath: String(format: "%@/%@-p-%02d.png", out, prefix, i + 1)))
}
print("pages \(doc.pageCount)")
