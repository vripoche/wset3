import PDFKit
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
print("pages:", doc.pageCount)
for i in 0..<doc.pageCount { let s = (doc.page(at: i)?.string ?? "").trimmingCharacters(in: .whitespacesAndNewlines); print(i+1, String(s.prefix(40)).replacingOccurrences(of: "\n", with: " | ")) }
