import PDFKit
import AppKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
print("pages:", doc.pageCount)
for s in a[3...] {
  let i = Int(s)! - 1
  guard let page = doc.page(at: i) else { continue }
  let img = page.thumbnail(of: NSSize(width: 900, height: 1273), for: .mediaBox)
  let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(a[2])/p\(s).png"))
}
