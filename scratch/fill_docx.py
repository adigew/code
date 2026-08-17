import docx
from docx.shared import Inches

def fill_document():
    doc = docx.Document("Tez Tanıtım Dökümanı.docx")
    
    # 1. Fill Table 0
    table = doc.tables[0]
    
    # Row 1: Kayıtlı olduğu lisansüstü program
    cell_program = table.cell(1, 1)
    cell_program.text = "" # Clear original text
    p_prog = cell_program.paragraphs[0]
    r_prog = p_prog.add_run("Siber Güvenlik Yüksek Lisans Programı")
    r_prog.font.name = "Calibri"
    r_prog.font.size = docx.shared.Pt(11)
    
    # Row 2: Tez savunması tarihi ve saati
    cell_datetime = table.cell(2, 1)
    cell_datetime.text = ""
    p_dt = cell_datetime.paragraphs[0]
    r_dt = p_dt.add_run("02.09.2026 - 10:00")
    r_dt.font.name = "Calibri"
    r_dt.font.size = docx.shared.Pt(11)
    
    # Row 3: Tez savunması yeri
    cell_loc = table.cell(3, 1)
    cell_loc.text = ""
    p_loc = cell_loc.paragraphs[0]
    r_loc = p_loc.add_run("Enformatik Enstitüsü Toplantı Salonu")
    r_loc.font.name = "Calibri"
    r_loc.font.size = docx.shared.Pt(11)
    
    # 2. Modify paragraphs
    # We will use paragraph indices from the inspection script
    
    # Paragraph 7: Tezin başlığı
    p7 = doc.paragraphs[7]
    p7.text = "" # Clear
    r7_label = p7.add_run("Tezin başlığı: ")
    r7_label.bold = True
    r7_text = p7.add_run("Çok Dilli Kimlik Avı E-postası Tespitinde Üretken ve Kodlayıcı Dil Modellerinin Karşılaştırılması")
    r7_text.bold = True
    
    # Paragraph 9: Synopsis
    p9 = doc.paragraphs[9]
    p9.text = ""
    r9_label = p9.add_run("Synopsis: ")
    r9_label.bold = True
    r9_text = p9.add_run(
        "This thesis compares generative and encoder-based language models for multilingual phishing email detection on local, "
        "resource-constrained environments. Utilizing the synthetic Turkish OLTA-TR dataset built on Cialdini's persuasion principles, "
        "we train models to identify psychological manipulation rather than static keywords. Experimental results on MeAJOR and OLTA-TR "
        "demonstrate that while generative models exhibit latency issues and formatting instability due to a helpful AI bias, "
        "fine-tuned classification models achieve superior accuracy, highlighted by mmBERT's 99.49% Macro F1-Score. "
        "A dual-layer interpretability framework is also introduced to explain model decisions, concluding that classification "
        "models provide more secure real-time defense."
    )
    
    # Paragraph 11: Sinopsis
    p11 = doc.paragraphs[11]
    p11.text = ""
    r11_label = p11.add_run("Sinopsis: ")
    r11_label.bold = True
    r11_text = p11.add_run(
        "Bu tez, kaynak kısıtlı yerel sistemlerde çok dilli kimlik avı tespiti için üretken ve kodlayıcı tabanlı dil modellerini "
        "karşılaştırmalı olarak değerlendirmektedir. Cialdini'nin ikna prensiplerine dayalı sentetik OLTA-TR veri seti kullanılarak, "
        "modellerin statik kelimeler yerine manipülatif psikolojik niyeti tanıması sağlanmıştır. MeAJOR ve OLTA-TR üzerindeki deneysel "
        "sonuçlar, üretken modellerin yardımsever yapay zeka yanlılığı sebebiyle gecikme ve format hataları yaşadığını, buna karşılık "
        "ince ayarlı sınıflandırma modellerinin yüksek doğruluk sağladığını ve mmBERT'in %99.49 Macro F1-Skoru elde ettiğini göstermiştir. "
        "Karar mekanizmalarını açıklamak için çift katmanlı bir yorumlanabilirlik çerçevesi sunulmuş ve sınıflandırma modellerinin "
        "gerçek zamanlı savunma için daha güvenilir olduğu sonucuna varılmıştır."
    )
    
    # Paragraph 13: Abstract
    p13 = doc.paragraphs[13]
    p13.text = ""
    r13_label = p13.add_run("Abstract: ")
    r13_label.bold = True
    r13_text = p13.add_run(
        "This thesis evaluates 25 language models to compare generative and classification architectures for phishing email "
        "detection in resource-constrained local environments. A major challenge in modern cybersecurity is the lack of "
        "localized, psychologically accurate threat data for languages other than English. To address this gap, we used the "
        "collaboratively developed OLTA-TR dataset. Built on Cialdini's principles of persuasion, this synthetic Turkish "
        "corpus trains models to recognize manipulative intent rather than just filtering static keywords. Because endpoint "
        "security often requires running models locally, we managed hardware limitations using QLoRA fine-tuning and 4-bit "
        "quantization techniques. Experimental results combining the MeAJOR archive and OLTA-TR show that generative models "
        "consistently suffer from a helpful AI bias. While this bias caused formatting errors, the underlying autoregressive "
        "decoding process introduced critical latency issues when integrating these models into automated workflows. In contrast, "
        "smaller classification models adhered to formatting constraints consistently and completed their analysis in under a "
        "second. Most notably, the mmBERT model achieved a 99.49% Macro F1-Score, showing that effective phishing email "
        "detection relies mostly on recognizing psychological intent rather than language-specific grammar. To explain how "
        "these models make decisions, we introduced a dual-layer interpretability framework. Ultimately, while generative "
        "models are flexible, fine-tuned classification models offer a more reliable and secure method for real-time defense."
    )
    
    # Paragraph 15: Özet
    p15 = doc.paragraphs[15]
    p15.text = ""
    r15_label = p15.add_run("Özet: ")
    r15_label.bold = True
    r15_text = p15.add_run(
        "Bu tez, kaynak kısıtlı yerel sistemlerde kimlik avı e-postası tespiti için üretken ve sınıflandırma tabanlı 25 dil "
        "modelini karşılaştırmalı olarak değerlendirmektedir. Modern siber güvenlikteki temel zorluklardan biri, İngilizce "
        "dışındaki diller için yerelleştirilmiş ve psikolojik derinliğe sahip tehdit verisinin eksikliğidir. Bu boşluğu "
        "doldurmak amacıyla, ortaklaşa geliştirilen sentetik OLTA-TR veri seti kullanılmıştır. Cialdini'nin ikna prensiplerine "
        "dayanan bu Türkçe veri seti, modellerin sadece statik kelimeleri filtrelemek yerine doğrudan manipülatif niyeti "
        "tanımasını sağlar. Uç nokta güvenliği genellikle modellerin yerel olarak çalıştırılmasını gerektirdiğinden, donanım "
        "kısıtlamaları QLoRA ince ayar ve 4-bit niceleme yöntemleriyle aşılmıştır. MeAJOR arşivi ve OLTA-TR'yi birleştiren "
        "deneysel sonuçlar, üretken modellerin sürekli olarak bir yardımsever yapay zeka yanlılığı gösterdiğini kanıtlamaktadır. "
        "Bu yanlılık format hatalarına yol açarken, üretken modellerin otoregresif yapısı otomatik iş akışlarında kritik "
        "gecikmelere neden olmuştur. Buna karşılık, daha küçük sınıflandırma modelleri format kurallarına tam olarak uymuş ve "
        "saniyenin altında işlem yapabilmiştir. Özellikle mmBERT modeli %99.49 Macro F1-Skoru elde ederek, etkili kimlik avı "
        "e-postası tespitinin dile özgü dilbilgisinden ziyade psikolojik niyeti tanımaya dayandığını göstermiştir. Bu modellerin "
        "kararlarını nasıl aldığını açıklamak için çift katmanlı yorumlanabilirlik çerçevesi sunulmuştur. Sonuç olarak, "
        "üretken modeller esnek olsa da, sınıflandırma modelleri gerçek zamanlı kurumsal savunma için çok daha güvenilir bir "
        "yöntem sunmaktadır."
    )
    
    # Paragraph 17: İmge (Instruction text placeholder)
    p17 = doc.paragraphs[17]
    p17.text = ""
    r17_label = p17.add_run("İmge:")
    r17_label.bold = True
    
    # Let's insert the image in Paragraph 18 (which is currently empty)
    p18 = doc.paragraphs[18]
    p18.text = ""
    r18 = p18.add_run()
    # Adding picture to the run (Width = 4.5 Inches to fit the document margins nicely and keep details clear)
    r18.add_picture("figures/overall_drawio_4_3.png", width=Inches(4.5))
    
    # Set paragraph alignment to center for the image paragraph
    p18.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    
    # Save the document
    doc.save("Tez Tanıtım Dökümanı_final.docx")
    print("Document successfully filled and saved to Tez Tanıtım Dökümanı_final.docx!")

if __name__ == "__main__":
    fill_document()
