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
| Crime Cartoon Story Video · ชุดภาพ M7 และแม่แบบบทจากไฟล์ที่ผู้ใช้จัดให้ | [ไฟล์ประกอบ M7](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/upstream/crime) และ [ประกาศฟอนต์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/07-fonts.txt) |
| Three.js ในโมดูลที่ใช้กราฟิกสามมิติ | [MIT](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/three.txt) |
| Noto Thai | [OFL และประกาศฟอนต์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/notices/font.txt) |

ประกาศต้นฉบับอาจระบุส่วนประกอบที่ไม่ได้รวมไว้ในเวิร์กช็อปนี้ เจ้าของเครื่องหมายการค้าแต่ละรายยังคงสิทธิ์ของตน ไม่มีการกล่าวอ้างการรับรองจากผู้พัฒนาต้นทาง

## เสียงและแพ็กเกจที่ติดตั้งแยก

[OmniVoice](https://huggingface.co/k2-fsa/OmniVoice#license) ระบุว่าโค้ดอยู่ภายใต้ Apache 2.0 ส่วนโมเดลที่ฝึกแล้วอยู่ภายใต้ CC BY-NC ให้ตรวจเงื่อนไขกับเจ้าของสิทธิ์ก่อนใช้เชิงพาณิชย์ การดาวน์โหลดไฟล์ตัวอย่างเสียงที่เผยแพร่ในรีโปนี้ไม่ได้ให้สิทธิ์เพิ่มเติมในโมเดล

ตัวติดตั้งใช้แพ็กเกจภายนอก เช่น PyTorch, torchaudio, NumPy, SciPy, SoundFile, Playwright และ imageio-ffmpeg ตามเงื่อนไขของแต่ละแพ็กเกจ เรียกเบราว์เซอร์และ FFmpeg ในเครื่องเป็นโปรแกรมแยกต่างหาก

## โมดูลของรุ่น 2

สำหรับ M1–M6 ตัวติดตั้งดึงแต่ละรีโปจากต้นทางตาม [รายการรุ่นและตำแหน่งไฟล์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/sources.json) และตรวจค่าแฮชของคำสั่งกับไฟล์ผลิตหลักก่อนเรียกใช้ ชุดคำสั่งต้นฉบับและประกาศสิทธิ์ที่แนบมาอยู่ที่ [upstream](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/upstream) ไฟล์อื่นในรีโปต้นทางยังคงอยู่ภายใต้เงื่อนไขของผู้สร้างแต่ละราย รวมถึงเสื้อผ้า ตัวละคร แบบจำลอง เครื่องหมายการค้า และฟอนต์ โปรดตรวจสิทธิ์ของสินทรัพย์ก่อนใช้กับงานเชิงพาณิชย์ ชุดเสียงของเวิร์กช็อปเชื่อมแยกจากขั้นตอนเสียงเริ่มต้นของแต่ละโมดูล

## M7

ชุด crime-cartoon-story-video มาจาก ZIP ที่เจ้าของเวิร์กช็อปจัดให้ ไฟล์ที่ได้รับไม่มีใบอนุญาตแยกสำหรับโค้ดและบท โปรดตรวจสิทธิ์กับเจ้าของผลงานก่อนเผยแพร่ต่อหรือใช้เชิงพาณิชย์ ฟอนต์ Cinzel, Itim, Kanit และ Prompt มีประกาศของแต่ละชุดแยกไว้ข้างต้น

ตัวติดตั้งตรวจ SHA-256 ของ native.zip และส่วนประกอบก่อนใช้ แพ็กเกจรวมเอนจินวาดภาพ คู่มือ แม่แบบ ตัวอย่างโค้ดฉากและเครื่องมือที่เกี่ยวข้อง tools/effects.py ดัดแปลงจาก tools/audio.py ให้ส่งออกเฉพาะเสียงเหตุการณ์กับบรรยากาศ ตัดแทร็กเพลงและเสียงพูดตัวอย่างออก ส่วนเชื่อมต่อของเวิร์กช็อปใช้เครื่องเล่นภาพในเครื่องและเวลาเสียง OmniVoice
