# Gemma 3 270M Fine-Tuning Technical Notes & Constraints

Bu döküman, tezin metodoloji kısmında kullanılmak üzere Gemma 3 270M modelinin fine-tune edilme sürecindeki teknik kararları ve kısıtlamaları içerir.

## 1. Dizi Uzunluğu (Sequence Length) Analizi

Eğitim sürecinde `max_seq_length` değeri **768** olarak güncellenmiştir. Bu kararın rasyoneli şu şekildedir:

*   **Veri Seti Kapsama Oranı:** Yapılan tokenizer analizine göre, 768 token sınırı veri setindeki e-postaların yaklaşık **%80**'ini kapsamaktadır. 
*   **Hız ve Performans:** 1024 token sınırında VRAM limitine (16GB) takılan RTX 4090, 768 token ile "paging" yapmadan tam hızda çalışabilmektedir. Bu, eğitim süresini günlerden saatler mertebesine indirmiştir.
*   **Oltalama Mantığı Rasyoneli:** Phishing (oltalama) saldırılarında saldırganın asıl niyetini belli eden unsurlar (sahte linkler, aciliyet bildiren emir kipleri, manipülatif giriş cümleleri) genellikle metnin ilk kısımlarında yer alır. 1024 token (~700-800 kelime), bir e-posta analizi için semantik anlamı korumak adına fazlasıyla yeterlidir.
*   **Model Boyutu ve Dikkat (Attention) Mekanizması:** 270M parametreli modellerde çok uzun bağlam (context) pencereleri, "bağlam içinde kaybolma" (lost in the middle) riskini artırabilir. 1024 token, modelin odak noktasını koruması için optimal bir değerdir.

## 2. Donanım ve Bellek Optimizasyonu (RTX 4090 16GB)

138,715 örneklik büyük bir veri setiyle çalışırken 16GB VRAM kapasitesini aşmamak için aşağıdaki teknikler uygulanmıştır:

*   **4-bit Quantization (QLoRA):** Model ağırlıkları 4-bit (NF4) modunda yüklenerek bellek kullanımı %70 oranında azaltılmıştır.
*   **Gradyan Biriktirme (Gradient Accumulation):** Gerçek `batch_size` 2 olarak tutulurken, gradyanlar 16 adımda bir biriktirilerek efektif `batch_size` değeri 32'ye çıkarılmıştır. Bu, kısıtlı VRAM ile stabil bir öğrenme sağlar.
*   **Paged Optimizer:** `paged_adamw_8bit` kullanılarak geçici bellek patlamaları (spikes) sırasında verinin CPU belleğine taşınması (offloading) sağlanmış ve CUDA OOM hatalarının önüne geçilmiştir.
*   **Gradient Checkpointing:** Bellek kullanımını düşürmek adına ara katman aktivasyonları saklanmak yerine ihtiyaç anında tekrar hesaplanacak şekilde konfigüre edilmiştir.

## 3. Eğitim Stratejisi Güncellemesi (1 Epoch)

Veri setinin büyüklüğü (138k örnek) göz önüne alınarak eğitim **1 epoch** ile sınırlandırılmıştır. 
*   **Rasyonel:** Büyük veri setlerinde modeller genellikle ilk epoch sonunda ana örüntüleri öğrenir. Ekstra epochlar, küçük modellerde (270M) aşırı öğrenme (overfitting) riskini artırabilir.

## 4. Unsloth ve Windows Deneyimi & Karar

Eğitim sürecinde Unsloth kütüphanesinin (hızlı eğitim kütüphanesi) kullanımı üzerine yapılan kapsamlı denemeler sonucunda aşağıdaki karar verilmiştir:

*   **Teknik Engel:** Resmi Unsloth Windows/Conda rehberi takip edilmesine rağmen, `triton` kütüphanesinin Windows çekirdek uyumsuzluğu (`AttrsDescriptor` hatası) aşılamamıştır. Bu, Windows ekosistemindeki Unsloth/Triton paketlerinin güncel sürüm uyumsuzluklarından kaynaklanan kalıcı bir kısıttır.
*   **Stratejik Karar:** Eğitimin güvenilirliğini ve tezin bilimsel doğruluğunu tehlikeye atmamak adına, deneysel yamalar yerine endüstri standardı olan **Native Transformers/PEFT** stack'ine geri dönülmüştür.
*   **Optimizasyon:** Unsloth'un yokluğunu telafi etmek için eğitim **1 epoch**'a düşürülmüş ve **768 dizi uzunluğu** ile stabilize edilmiştir. Bu sayede RTX 4090 üzerinde paging sorunu yaşanmadan güvenli ilerleme sağlanmıştır.


## 3. Özet İstatistikler (Gemma 3 Tokenizer)
*   **Mean Length:** 785
*   **P50 (Median):** 276
*   **P80:** 833
*   **P85:** 1080
*   **P90:** 1536

*Not: Bu veriler tezin "Uygulama" ve "Metodoloji" bölümlerini desteklemek amacıyla kaydedilmiştir.*
