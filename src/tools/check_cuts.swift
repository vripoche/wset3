import PDFKit
// For each card: page holding its title as a card header (title followed by its first badge) vs page holding its last words
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
func norm(_ s: String) -> String { String(s.precomposedStringWithCompatibilityMapping.unicodeScalars.filter { !CharacterSet.whitespacesAndNewlines.contains($0) }.map(Character.init)) }
let pages = (0..<doc.pageCount).map { norm(doc.page(at: $0)?.string ?? "") }
var bad = 0
for l in try! String(contentsOfFile: a[2]).split(separator: "\n") {
  let f = l.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
  let head = norm(f[1] + f[3]), tail = norm(f[2])
  guard let tp = pages.firstIndex(where: { $0.contains(head) }) else { print("head?", f[0]); continue }
  guard let ep = (tp..<pages.count).first(where: { pages[$0].contains(tail) }) else { print("tail?", f[0]); continue }
  if ep != tp { print("CUT", f[0], tp+1, "->", ep+1); bad += 1 }
}
print("pages:", pages.count, "cut:", bad)
