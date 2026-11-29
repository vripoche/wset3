import PDFKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
func norm(_ s: String) -> String { String(s.precomposedStringWithCompatibilityMapping.unicodeScalars.filter { !CharacterSet.whitespacesAndNewlines.contains($0) }.map(Character.init)) }
var bad = 0
for (i, l) in try! String(contentsOfFile: a[2]).split(separator: "\n").enumerated() {
  let f = l.split(separator: "\t").map(String.init)
  let p = norm(doc.page(at: i)?.string ?? "")
  if !p.contains(norm(f[1])) { print("END NOT ON PAGE", f[0], f[1]); bad += 1 }
}
print("checked, missing ends:", bad)
