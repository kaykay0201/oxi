// Scratch measurement helper (not committed): the browser's docx_to_pdf path.
fn main() {
    std::thread::Builder::new().stack_size(256 << 20).spawn(|| {
        let a: Vec<String> = std::env::args().collect();
        let data = std::fs::read(&a[1]).unwrap();
        let doc = oxidocs_render::pdf::docx_pages(&data, None).unwrap();
        std::fs::write(&a[2], oxipdf_core::write_pdf_checked(&doc).unwrap()).unwrap();
    }).unwrap().join().unwrap();
}
