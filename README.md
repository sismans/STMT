# STMT — Soğutma Tesisatı Modelleme ve Tasarım / Cooling Installation Modeling and Design

<h2 align="center">⬇ <a href="https://github.com/sismans/STMT/releases/latest/download/STMT-windows.exe">Windows için indir · Download for Windows</a></h2>
<h2 align="center">⬇ <a href="https://github.com/sismans/STMT/releases/latest/download/STMT-linux">Linux için indir · Download for Linux</a></h2>
<p align="center"><b>Sürüm / Version 1.3</b> · Tek dosya, kurulum gerektirmez · Single file, no installation</p>

---

[Türkçe](#türkçe) · [English](#english)

---

## Türkçe

STMT; buhar sıkıştırmalı tek kademeli ve kaskad soğutma çevrimlerini çözen, P-h ve T-s diyagramlarını çizen, gerçek kompresör modellerini (adiyabatik, politropik, Nelson-James, Lee, Ramaraj, Elgendy, Şişman) kullanabilen ücretsiz bir yazılımdır. Akışkan özelikleri CoolProp ile hesaplanır. **Tek dosyadır, kurulum gerektirmez.**

### İndirme

En güncel sürüm: **[Releases sayfası](https://github.com/sismans/STMT/releases/latest)**

| İşletim sisteminiz | İndirilecek dosya | Nasıl açılır |
|---|---|---|
| Windows 10/11 | `STMT-windows.exe` | Çift tıklayın. Windows "tanınmayan uygulama" uyarısı verirse *Ek bilgi → Yine de çalıştır*. |
| Linux (Pardus, Debian, Ubuntu vb.) | `STMT-linux` | Terminalde `chmod +x STMT-linux` yazın, sonra `./STMT-linux`. |

Her iki dosya da taşınabilirdir: Python, CoolProp ve diğer bütün kütüphaneler dosyanın içindedir, ayrıca bir şey yüklemeniz gerekmez.

### Sürüm 1.3'teki düzeltme
- Tek kademeli çevrimde iç ısı değiştiricinin (IHX) ısı yükü, ortalama özgül ısı yerine doğrudan buhar tarafındaki entalpi farkıyla hesaplanır. Böylece IHX'in sıvı ve buhar tarafındaki ısı akışları tam olarak eşittir. STK çoğu durumda %0,01'den az, büyük IHX sıcaklık farklarında en çok yaklaşık %0,2 değişir.

### Sürüm 1.2'deki düzeltmeler
- Kaskad çevrimde kompresör işi, politropik, Nelson-James, Lee, Elgendy ve Şişman modellerinde tek kademeli çevrimle aynı tanımlarla hesaplanır. Önceki sürümde bu modellerin kaskad hesabında emme ve basma basınçları bazı terimlerde yer değiştirmişti; adyabatik model (sabit izentropik verim) etkilenmemişti.
- Kaskad çevrimde zeotropik karışımlar (R404A, R407C vb.) için yoğuşma basıncı tek kademeli çevrimde olduğu gibi çiğ noktasından alınır, aşırı soğutma kabarcık noktasından ölçülür.

### Sürüm 1.1'deki yenilikler
- Kaskad çevrimde yüksek (A) ve alçak (B) devre için isteğe bağlı iç ısı değiştirici (IHX). IHX, sıvı tarafındaki sıcaklık düşüşüyle (dT_IHX) tanımlanır; 0 girilirse IHX kullanılmaz.
- IHX'li kaskad çevrimde P-h ve T-s diyagramlarında 1'', 3'', 5'' ve 7'' hal noktaları gösterilir.

### Kullanım
Yazılımı açın, soğutma yükü, buharlaşma ve yoğuşma sıcaklığı, akışkan ve kompresör modelini girin, **Çözümle ve Çiz** düğmesine basın. Ayrıntılar yazılımın içindeki *Yardım* düğmesinde ve e-kitapta anlatılmıştır.

### Atıf (rica)
Bu yazılımı bir çalışmanızda kullanırsanız, aşağıdaki yayınlara atıf yapmanız bizi memnun eder:

1. Şişman, S., İpekoğlu, M., Parmaksızoğlu, İ. C. (2023). A Compressor Model to Determine Cooling Cycle Efficiencies and Performances Without or With Internal Heat Exchanger for Specific Refrigerant. *Journal of Chinese Society of Mechanical Engineers*, 44(4).
2. Şişman, S. *Metal köpük iç ısı değiştiricili R404A soğutma çevriminin ısıl modellenmesi ve deneysel olarak incelenmesi.* Doktora tezi. http://hdl.handle.net/11527/26983
3. Şişman, S., İpekoğlu, M., Parmaksızoğlu, İ. C. (2023). Cooling Performance Prediction of a Metal Foam Internal Heat Exchanger: An Artificial Neural Network Approach. *Heat Transfer Research*, 54. https://doi.org/10.1615/HeatTransRes.2023045436
4. Şişman, S., İpekoğlu, M., Parmaksızoğlu, İ. C. (2026). Developing ANN-Based Metal Foam Pressure Drop Correlations to Optimize IHX Length in Low-GWP Cooling Systems. *Journal of Thermal Analysis and Calorimetry*. https://doi.org/10.1007/s10973-026-16294-6

GitHub'ın "Cite this repository" düğmesi (`CITATION.cff`) bu bilgiyi hazır verir.

### Lisans
MIT Lisansı: ücretsiz, serbestçe kullanılabilir, değiştirilebilir ve dağıtılabilir. Yazılım "olduğu gibi" sunulur; sonuçların doğruluğundan kullanıcı sorumludur. Ayrıntı: [LICENSE](LICENSE).

---

## English

STMT is a free tool that solves single-stage and cascade vapour-compression refrigeration cycles, plots P-h and T-s diagrams, and offers several real-compressor models (adiabatic, polytropic, Nelson-James, Lee, Ramaraj, Elgendy, Şişman). Fluid properties are computed with CoolProp. **It is a single file; no installation is required.**

### Download

Latest version: **[Releases page](https://github.com/sismans/STMT/releases/latest)**

| Your system | File to download | How to open |
|---|---|---|
| Windows 10/11 | `STMT-windows.exe` | Double-click. If Windows warns about an unrecognised app, choose *More info → Run anyway*. |
| Linux (Pardus, Debian, Ubuntu, …) | `STMT-linux` | In a terminal: `chmod +x STMT-linux`, then `./STMT-linux`. |

Both files are portable: Python, CoolProp and all other libraries are bundled; nothing else needs to be installed.

### Fix in version 1.3
- In the single-stage cycle, the heat duty of the internal heat exchanger (IHX) is computed from the vapour-side enthalpy difference instead of a mean specific heat, so the liquid- and vapour-side heat flows of the IHX are exactly equal. COP changes by less than 0.01 % in most cases and by up to about 0.2 % for large IHX temperature differences.

### Fixes in version 1.2
- In the cascade cycle, compressor work for the polytropic, Nelson-James, Lee, Elgendy and Şişman models is computed with the same definitions as in the single-stage cycle. In the previous version suction and discharge pressures were swapped in some terms of these models in the cascade calculation; the adiabatic model (constant isentropic efficiency) was not affected.
- In the cascade cycle, the condensing pressure of zeotropic blends (R404A, R407C, etc.) is taken at the dew point and subcooling is measured from the bubble point, as in the single-stage cycle.

### What's new in version 1.1
- Optional internal heat exchanger (IHX) for the high (A) and low (B) stage of the cascade cycle, defined by the liquid-side temperature drop (dT_IHX); 0 means no IHX.
- State points 1'', 3'', 5'' and 7'' are shown on the P-h and T-s diagrams of the cascade cycle with IHX.

### Usage
Start the program, enter cooling load, evaporating and condensing temperatures, refrigerant and compressor model, then press **Çözümle ve Çiz** (Solve and Plot). See the in-app *Help* button and the e-book for details.

### Citation (kindly requested)
If you use this software in your work, we would appreciate a citation of the publications listed in the Turkish section above. GitHub's "Cite this repository" button (`CITATION.cff`) provides them ready-made.

### License
MIT License: free to use, modify and distribute. The software is provided "as is"; users are responsible for verifying results. See [LICENSE](LICENSE).
