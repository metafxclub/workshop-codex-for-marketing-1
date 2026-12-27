# สิทธิ์และที่มาของส่วนประกอบ

การติดตั้งนี้รวมเครื่องมือที่เลือกและส่วนเชื่อมต่อที่พัฒนาสำหรับเวิร์กช็อป โค้ดที่นำมาปรับใช้คงข้อความลิขสิทธิ์และเงื่อนไขไว้ใน [notices](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices) ซึ่งจะถูกติดตั้งไปพร้อมกับสกิลด้วย

| ส่วนประกอบ | ใบอนุญาตในชุดติดตั้ง |
|---|---|
| Storytelling Motion · FlatKit และ PersonKit | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/01.txt) |
| Town Story Engine · การเขียนบท ระบบจัดฉาก การเคลื่อนไหวและตัวเรนเดอร์ Blender | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/02.txt) |
| Codex Cartoon 3D Shorts · ตัวละคร | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/03.txt) |
| Papercut Shorts · ภาพกระดาษและระบบคิว | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/04.txt) |
| Ghost Shorts Director · แนวทางผีไทย | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/05.txt) |
| Silhouette Studio · ตัวละครและข้อต่อ | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/06.txt) และ [ประกาศต้นฉบับ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/06-notice.txt) |
| Three.js ในโมดูลที่ใช้กราฟิกสามมิติ | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/three.txt) |
| Noto Thai | [OFL และประกาศฟอนต์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/font.txt) |

ประกาศต้นฉบับอาจระบุส่วนประกอบที่ไม่ได้รวมไว้ในเวิร์กช็อปนี้ เจ้าของเครื่องหมายการค้าแต่ละรายยังคงสิทธิ์ของตน ไม่มีการกล่าวอ้างการรับรองจากผู้พัฒนาต้นทาง

## เสียงและแพ็กเกจที่ติดตั้งแยก

[OmniVoice](https://huggingface.co/k2-fsa/OmniVoice#license) ระบุว่าโค้ดอยู่ภายใต้ Apache 2.0 ส่วนโมเดลที่ฝึกแล้วอยู่ภายใต้ CC BY-NC ให้ตรวจเงื่อนไขกับเจ้าของสิทธิ์ก่อนใช้เชิงพาณิชย์ การดาวน์โหลดไฟล์ตัวอย่างเสียงที่เผยแพร่ในรีโปนี้ไม่ได้ให้สิทธิ์เพิ่มเติมในโมเดล

ตัวติดตั้งใช้แพ็กเกจภายนอก เช่น PyTorch, torchaudio, NumPy, SciPy, SoundFile, Playwright และ imageio-ffmpeg ตามเงื่อนไขของแต่ละแพ็กเกจ เรียกเบราว์เซอร์และ FFmpeg ในเครื่องเป็นโปรแกรมแยกต่างหาก

## โมดูลของรุ่น 2

ตัวติดตั้งดึงแต่ละรีโปจากต้นทางตาม [รายการรุ่นและตำแหน่งไฟล์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/sources.json) และตรวจค่าแฮชของคำสั่งกับไฟล์ผลิตหลักก่อนเรียกใช้ ชุดคำสั่งต้นฉบับและประกาศสิทธิ์ที่แนบมาอยู่ที่ [upstream](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/upstream) ไฟล์อื่นในรีโปต้นทางยังคงอยู่ภายใต้เงื่อนไขของผู้สร้างแต่ละราย รวมถึงเสื้อผ้า ตัวละคร แบบจำลอง เครื่องหมายการค้า และฟอนต์ โปรดตรวจสิทธิ์ของสินทรัพย์ก่อนใช้กับงานเชิงพาณิชย์ ชุดเสียงของเวิร์กช็อปเชื่อมแยกจากขั้นตอนเสียงเริ่มต้นของแต่ละโมดูล
