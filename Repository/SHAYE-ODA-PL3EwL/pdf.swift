import PDFKit
let doc = PDFDocument(url:URL(fileURLWithPath:CommandLine.arguments[1]))!
for i in 0..<doc.pageCount {
 let p=doc.page(at:i)!
 print(i+1,p.string ?? "")
 let data=p.thumbnail(of:NSSize(width:520,height:730),for:.mediaBox).tiffRepresentation!
 try! data.write(to:URL(fileURLWithPath:"page\(i).tiff"))
}
