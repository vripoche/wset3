import PDFKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
func norm(_ s: String) -> String { String(s.precomposedStringWithCompatibilityMapping.unicodeScalars.filter { !CharacterSet.whitespacesAndNewlines.contains($0) }.map(Character.init)) }
let pages = (0..<doc.pageCount).map { norm(doc.page(at: $0)?.string ?? "") }
var i = 2
while i + 2 < a.count + 1 && i + 2 <= a.count {
  let name = a[i], start = norm(a[i+1]), end = norm(a[i+2])
  let sp = pages.indices.filter { pages[$0].contains(start) }.map { $0 + 1 }
  let ep = pages.indices.filter { pages[$0].contains(end) }.map { $0 + 1 }
  print(name, "début", sp, "fin", ep, sp == ep && sp.count == 1 ? "OK" : "À VOIR")
  i += 3
}
