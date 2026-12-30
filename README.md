# Workshop Codex for Marketing - 1

**เลือกภาพ 7 ชุดและวิธีเล่า 7 แบบ จับคู่ได้ 49 แบบ** บอกรหัสเดียวเพื่อใช้คู่เดิม หรือเลือกแยกกัน เช่น “ใช้ภาพ M2 เล่าแบบ M1 เรื่องผีโรงพยาบาล” แล้วลองฟังเสียงก่อนทำคลิปแนวตั้ง 1080 × 1920 บนเครื่องของคุณ

![ตัวอย่างภาพ M1 ถึง M7](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/board.jpg)

**เริ่มด้วยเสียงคู่** [ฟังคราม](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m08-voice.mp3) · [ฟังแพร](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f02-voice.mp3) · [ฟังเสียงรวม](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/OmniVoice-Reel.mp3) · [เปิดภาพขนาดเต็ม](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/board.jpg)

## ติดตั้งหรืออัปเดตผ่านแชต

คัดลอกข้อความนี้ให้ Codex บนคอมพิวเตอร์

```text
ติดตั้ง https://github.com/metafxclub/workshop-codex-for-marketing-1
อ่าน README.md และ AGENTS.md แล้วติดตั้งให้ครบ ตรวจ OmniVoice ในเครื่องก่อน ใช้ของเดิมถ้ามี
เสร็จแล้วแสดงตาราง M1–M7 ในแชตพร้อมคำแนะนำสลับคู่ ภาพตัวอย่าง ลิงก์แท็บจับคู่ และเสียงครามกับแพร
```

การติดตั้งครั้งแรกใช้เน็ตสำหรับแพ็กเกจและโมเดลที่ยังไม่มี โมเดลมีขนาดประมาณ 3.27 GB ควรเตรียมพื้นที่ว่างสำหรับแพ็กเกจและไฟล์งานด้วย ใช้เสียง **OmniVoice ในเครื่องเท่านั้น** หลังติดตั้งครบแล้วสคริปต์สร้างเสียงและภาพทำงานในเครื่อง การสนทนาใน Codex เป็นอีกส่วนหนึ่ง

> [ผู้พัฒนา OmniVoice ระบุว่าโมเดลที่ฝึกแล้วใช้ CC BY-NC](https://huggingface.co/k2-fsa/OmniVoice#license) ควรตรวจสิทธิ์ก่อนใช้กับคอร์สที่เก็บเงิน โฆษณา หรืองานเชิงพาณิชย์

เปิดแชตใหม่แล้วเรียก `$workshop-1` หรือเริ่มด้วยไอเดียนี้

> $workshop-1 อยากทำเรื่องผีหนึ่งนาทีในห้องเช่า มีคนส่งกุญแจมาให้ทุกคืน ช่วยเลือกภาพสองแบบให้ดูก่อน แล้วให้ลองฟังคนที่จะมาเล่นเป็นเจ้าของห้องกับผู้เช่า

## เลือกภาพกับวิธีเล่าเรื่อง

เมื่อติดตั้งหรืออัปเดตผ่าน Codex สำเร็จ ให้เริ่มจากตารางนี้ในแชตได้ทันที

| หมายเลข | สไตล์ภาพ | วิธีเล่าเรื่อง | เหมาะกับเรื่อง |
|---|---|---|---|
| M1 | การ์ตูนต้นฉบับ | เปิดปม ไต่ระดับ แล้วทิ้งคำถาม | ปริศนา ห้องลับ เรื่องหักมุม |
| M2 | เมืองบล็อก 3D | พลิกสถานการณ์ด้วยช่องโหว่ของกฎ | ผจญภัย โลกสมมติ เมืองต้องห้าม |
| M3 | การ์ตูนในฉาก 3D | เล่าเหตุชวนสงสัย แล้วไขสาเหตุ | เรื่องเหลือเชื่อ สารคดี ตำนาน |
| M4 | กระดาษตัด | ค่อย ๆ เผยคำตอบทีละขั้น | นิทาน สาระน่ารู้ เรื่องสินค้า |
| M5 | ผีไทย 2D | ซ่อนเบาะแสแล้วหักมุมตอนจบ | เรื่องผีไทย ซีรีส์สยองขวัญ |
| M6 | ละครเงา | ให้คำพูดสุดท้ายพลิกความหมายของสิ่งของ | ดราม่า ครอบครัว เรื่องซึ้งใจ |
| M7 | การ์ตูนสืบสวน 2D | นักสืบตามรอยตัวเลขที่ขัดกับคำให้การ | คดีปริศนา สืบสวน เรื่องหลอน |

**วิธีเลือก** บอกหัวข้อสั้น ๆ ก็เริ่มได้ แนวเรื่องในตารางเป็นเพียงคำแนะนำ

- **ใช้คู่เดิม** พิมพ์ “เลือก M1 เรื่องผีโรงพยาบาล” จะได้ทั้งภาพและวิธีเล่าของ M1
- **สลับคู่** พิมพ์ “ใช้ภาพ M2 เล่าแบบ M1 เรื่องผีโรงพยาบาล” จะได้ภาพเมืองบล็อก 3D กับโครงเรื่องห้าช่วงของ M1
- **มีบทอยู่แล้ว** พิมพ์ “คงบทเดิม เปลี่ยนเฉพาะภาพเป็น M4” เพื่อใช้ภาพกระดาษตัด

จับคู่ได้ 49 แบบ เลือกภาพ M1 แบบหน้าตรงหรือหันข้างได้ ส่วนภาพ M2 เลือกแบบปกติ เทปหลอน หรือกล้องวงจรปิดได้

### ถ้าชอบเลือกด้วยภาพ

กดลิงก์ **เปิดแท็บเลือกภาพและวิธีเล่าเรื่อง** ในแชต

1. **เลือกภาพ** กดภาพที่ชอบ ระบบจับคู่กับวิธีเล่าของชุดเดียวกันให้ทันที
2. **วิธีเล่าเรื่อง** ดูจังหวะการเล่าและตัวอย่างพล็อตทั้งเจ็ดแบบ เลือกอีกหมายเลขเพื่อใช้วิธีนั้นกับภาพเดิม เมื่อเลือกวิธีเล่าเองแล้ว เปลี่ยนภาพได้โดยคงวิธีเล่าไว้ กด “กลับไปใช้วิธีเล่าตามภาพ” เมื่ออยากให้จับคู่อัตโนมัติ

พิมพ์หัวข้อแล้วกด “คัดลอกคำสั่ง” และวางในแชต Codex หน้าเลือกทำงานในเครื่อง เมื่อต้องการเปิดอีกครั้ง พิมพ์ “$workshop-1 เปิดแท็บจับคู่ภาพกับวิธีเล่าเรื่อง”

| ลองสั่งในแชต | สิ่งที่จะได้ |
|---|---|
| เลือก M1 ทำเรื่องผีโรงพยาบาล | ใช้ทั้งภาพและโครงเล่าห้าช่วงของ M1 |
| คิดเรื่องผีโรงพยาบาลแบบ M1 แต่ใช้ภาพ M2 | ใช้พรอมต์ M1 วางปมและตอนจบ แล้วแสดงด้วยเมืองบล็อก 3D |
| วิเคราะห์เรื่องนี้ตามวิธี M5 ก่อน ยังไม่ต้องสร้างคลิป | วิเคราะห์เบาะแสและการเฉลยด้วยคู่มือผีไทย |
| คงบทเดิม เปลี่ยนเฉพาะภาพเป็น M4 | ใช้ฉากกระดาษตัดกับเรื่องเดิม |
| คงภาพเดิม เปลี่ยนวิธีเล่าเป็น M6 | ปรับบทเป็นละครสนทนาที่ใช้ของชิ้นเดียวผูกเรื่อง |

ถ้าบอกแค่หัวข้อ Codex จะใช้พรอมต์ต้นฉบับของวิธีเล่าที่เลือกคิดพล็อตให้ หากกำหนดว่า “ให้คนไข้เป็นคนช่วยพยาบาล จบแบบซึ้ง” ก็จะเรียบเรียงตามโจทย์นี้บนพรอมต์เดิม

### M7 · การ์ตูนสืบสวน 2D

![กฎสามข้อของลิฟต์สีแดง ภาพจากตอนตัวอย่าง M7](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/11.jpg)

> $workshop-1 เลือก M7 ทำเรื่องกฎสามข้อของลิฟต์สีแดง ให้เบสเป็นนักสืบและแพรเป็นพยาน

นักสืบเล่าคดีผ่านสิ่งที่ตัวเองเห็น ผู้ชมได้ตรวจตัวเลข เวลา และคำให้การก่อนเฉลย ลองพิมพ์ “ใช้ภาพ M7 เล่าแบบ M2” เพื่อใช้ภาพนักสืบกับเรื่องเมืองที่มีกฎประหลาด หรือ “ใช้ภาพ M2 เล่าแบบ M7” เพื่อให้ตัวละครในเมืองบล็อกออกตามคดี

### รหัสเดียวได้อะไรบ้าง

คลิกชื่อภาพเพื่อดูภาพเต็ม เลือกวิธีเล่าจากแถวเดียวกันหรือแถวอื่นก็ได้

| รหัส | ภาพ | วิธีเล่าของชุดนี้และเครื่องมือผลิตภาพ |
|---|---|---|
| M1 | [การ์ตูนต้นฉบับ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/01.jpg) | เปิดปม ปูเรื่อง ไต่ระดับ พาไปถึงจุดพีค แล้วทิ้งคำถาม เลือกหน้าตรง FlatKit หรือ [หันข้าง PersonKit](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/03.jpg) สร้างฉากด้วย HyperFrames |
| M2 | [เมืองบล็อก 3D](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/04.jpg) | เปิดด้วยกฎของเมืองและผลที่เกิดขึ้น ให้ตัวเอกใช้ช่องโหว่พลิกสถานการณ์ ใช้ชุดเขียนบท นักแสดง และการจัดฉากของ Town ใน Blender เลือกเทปหลอนหรือ CCTV ได้ |
| M3 | [การ์ตูนในฉาก 3D](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/07.jpg) | พาไปดูเหตุเหลือเชื่อแล้วใช้ภาพอธิบายสาเหตุ หรือเล่าตำนานตามฉบับที่เลือก จัดกล้องและตัวละครในฉาก Remotion |
| M4 | [กระดาษตัด](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/08.jpg) | เล่าที่มาทีละชั้น อธิบายวิธีทำงาน หรือเล่าเรื่องสินค้าจากปัญหาไปสู่หลักฐานจริง ใช้ระบบภาพกระดาษและคิวของชุดเดิม |
| M5 | [ผีไทย 2D](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/09.jpg) | เปิดด้วยภาพหลอน วางเบาะแส แล้วเฉลยให้ย้อนคิดถึงภาพแรก ถ้าเป็นซีรีส์จะวางตอนจบและเบาะแสข้ามตอนก่อน ชุดนี้กำกับเรื่องและภาพ ใช้ HTML/Canvas ในเครื่องเพื่อเรนเดอร์ |
| M6 | [ละครเงา](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/10.jpg) | ให้ของชิ้นเดียวเชื่อมบทสนทนาและจุดพลิก จบด้วยประโยคที่ทำให้คนดูเข้าใจของชิ้นนั้นใหม่ สร้างฉากและตัวละครด้วยสตูดิโอละครเงา |
| M7 | [การ์ตูนสืบสวน 2D](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/gallery/11.jpg) | ใช้แม่แบบนักสืบของ Crime Cartoon Story Video พาตามหลักฐานที่ขัดกับคำให้การ ใช้ตัวละครและฉาก Canvas ของชุดนี้ ส่งออกแนวตั้งและแนวนอนที่ 30 fps |

เมนูแสดง 7 ชุด ไม่แยกท่าหันหน้า สีเทป และมุมกล้องเป็นปลั๊กอินใหม่ รหัสเดิม 01–11 ยังอ่านได้ แต่ละงานต้องมีไฟล์ฉากของชุดที่เลือก ถ้าขาดตัวผลิตหรือไฟล์ฉาก ระบบจะบอกสิ่งที่ต้องเตรียมและหยุดก่อนส่งออก ดูชุดภาพและชุดเขียนเรื่องพร้อมรุ่นของแต่ละชุดใน film.engine.json ข้างคลิป

[ลองดูวิธีกำกับแต่ละแบบ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/references/directing.md) · [ดูบทสนทนาสองบรรทัด](plugins/workshop-codex-for-marketing-1/skills/workshop-1/examples/first.json) · [รูปแบบสคริปต์](plugins/workshop-codex-for-marketing-1/skills/workshop-1/references/script.md)

## กำกับเสียงตามสถานการณ์

ทั้งเจ็ดชุดใช้ [คู่มือกำกับเสียง OmniVoice](plugins/workshop-codex-for-marketing-1/skills/workshop-1/references/voice-direction.md) ร่วมกัน คงวิธีเล่าเรื่องที่เลือกไว้ แล้วกำกับน้ำเสียงและการเว้นวรรคทีละคิวตามสิ่งที่เกิดขึ้นในฉาก ใช้ได้เมื่อสลับภาพกับวิธีเล่าด้วย

> ใช้ภาพ M2 เล่าแบบ M1 เรื่องประตูต่างโลก ให้แพรชวนเพื่อนแบบสดใส พอเบสเห็นทะเลบนฟ้าให้หยุดมองนิดหนึ่ง ตอนคลื่นซัดให้รับส่งกันเร็ว ๆ

บอกอารมณ์เป็นภาษาธรรมดาได้ ถ้าต้องการเว้นตรงคำใดเป็นพิเศษ ให้ระบุคำและจำนวนวินาทีได้เลย

## ฟังตัวละครไทย 20 เสียง

เลือกชื่อเพื่อฟัง MP3 ถ้าหน้า GitHub ไม่เล่นเสียง ให้ใช้ปุ่มดาวน์โหลดหรือให้ Codex เปิดไฟล์จากเครื่องหลังติดตั้ง

| เสียงผู้ชาย | บทที่เหมาะ | เสียงผู้หญิง | บทที่เหมาะ |
|---|---|---|---|
| [ปั้น · m01](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m01-voice.mp3) | เด็กช่างสงสัย | [ขิม · f01](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f01-voice.mp3) | เด็กหญิงนักประดิษฐ์ |
| [โอม · m02](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m02-voice.mp3) | ชายหนุ่มพากย์กีฬา | [แพร · f02](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f02-voice.mp3) | หญิงสาวเสียงเย็น |
| [เขต · m03](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m03-voice.mp3) | ชายวัยทำงานอ่านข่าว | [จูน · f03](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f03-voice.mp3) | หญิงวัยผู้ใหญ่คุยพอดแคสต์ |
| [ลุงมั่น · m04](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m04-voice.mp3) | ชายสูงวัยเล่าเรื่องผี | [พิม · f04](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f04-voice.mp3) | หญิงวัยกลางคนเสียงชัด |
| [ต้น · m05](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m05-voice.mp3) | เสียงเล่าสารคดี | [ยายบัว · f05](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f05-voice.mp3) | หญิงสูงวัยเสียงอ่อนโยน |
| [อุ่น · m06](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m06-voice.mp3) | ชายหนุ่มเสียงนุ่มอบอุ่น | [เดือน · f06](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f06-voice.mp3) | หญิงเสียงลึกเย็น |
| [นที · m07](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m07-voice.mp3) | ชายหนุ่มเสียงทุ้มมั่นใจ | [ริน · f07](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f07-voice.mp3) | หญิงเสียงใส · เล่าเรื่องลึกลับ |
| [คราม · m08](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m08-voice.mp3) | ชายทุ้มลึก · เวรดึก | [วาด · f08](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f08-voice.mp3) | หญิงนุ่มชัด · สารคดีประวัติศาสตร์ |
| [ภู · m09](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m09-voice.mp3) | ชายสุขุม · สารคดีธรรมชาติ | [พลอย · f09](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f09-voice.mp3) | หญิงสดใส · บทสนทนา |
| [นนท์ · m10](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m10-voice.mp3) | ชายหนุ่ม · ละครชีวิต |  |  |
| [เบส · m11](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/m11-voice.mp3) | Bass4 · ชายทุ้มใส เล่าเรื่องลึกลับ |  |  |

**ตัวอย่างสถานการณ์** [เรื่องผี](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/01-ghost.mp3) · [ละคร](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/02-drama.mp3) · [สารคดี 1](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/03-doc.mp3) · [กลางคืน](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/04-night.mp3) · [สารคดี 2](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/05-doc.mp3) · [คดีลึกลับ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/06-case.mp3) · [ครอบครัว](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/07-family.mp3)

**เสียงต้นแบบอีก 5 ตัวเลือก** [a01 อัตโนมัติ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/a01.flac) · [a02 ชายหนุ่ม](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/a02.flac) · [a03 หญิงวัยทำงาน](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/a03.flac) · [a04 ชายสูงวัย](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/a04.flac) · [a05 หญิงกระซิบ](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/f02-whisper.flac)

[คลังอ้างอิงเสียง](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/voices.json) มี 46 เทคสำหรับตัวละครหลัก และเสียงต้นแบบ 5 รายการ มีไฟล์ที่ใช้ร่วมกัน 1 ไฟล์ เพิ่ม[เทคทางเลือกอีก 60 เทค](plugins/workshop-codex-for-marketing-1/skills/workshop-1/assets/voices/variants.json) รวมไฟล์ FLAC ที่ไม่ซ้ำ 110 ไฟล์ ใช้เป็นเสียงอ้างอิงพร้อมข้อความสำหรับสร้างบทใหม่ ทุกคนใช้โมเดลหลักร่วมกัน เทคกระซิบและกลัวแยกมีเฉพาะบางตัวละคร

## สำหรับ Codex ที่ได้รับคำสั่งให้ติดตั้ง

อ่าน [ขั้นตอนติดตั้งและเปิดเวิร์กช็อป](AGENTS.md) แล้วทำให้ครบในแชตเดียว เก็บโฟลเดอร์รีโปไว้ถาวร ใช้ Python 3.11 หรือ 3.12 และ venv เครื่อง Windows ที่ยังไม่มี Python ใช้ Install.ps1 เพื่อตรวจหาและติดตั้งด้วย uv หรือ WinGet เมื่อมีเครื่องมือดังกล่าว

```powershell
git clone https://github.com/metafxclub/workshop-codex-for-marketing-1.git "$HOME/.workshop-marketing-1/source"
Set-Location "$HOME/.workshop-marketing-1/source"
.\Install.ps1
```

เมื่อมี Python ที่รองรับแล้ว ใช้ `python -B -X utf8 install.py` จากรากรีโปบน Windows หรือ `python3.12 -B -X utf8 install.py` บน macOS/Linux การใช้เบราว์เซอร์บน Linux ต้องมีไลบรารีระบบของ Chromium

- M7 แนบมากับแพ็กเกจ ส่วนอีก 6 โมดูลใช้ Git ติดตั้งจากรุ่นที่ล็อกไว้ใน ~/.workshop-marketing-1/engines ใช้ Node.js พร้อม npm สำหรับ M1, M3 และ M6 ติดตั้งไลบรารีของชุดที่เลือกเมื่อเริ่มใช้งาน บน Windows x64 ระบบหา Blender เดิมก่อน หากไม่มีจะติดตั้งรุ่นพกพาให้ M2 บนระบบอื่นให้เตรียม Blender และกำหนด WORKSHOP_BLENDER เมื่อจำเป็น
- ตัวติดตั้งตรวจสภาพแวดล้อมปัจจุบัน ตำแหน่งที่บันทึกไว้ และโฟลเดอร์โมเดลที่พบบ่อย หากมี OmniVoice ในตำแหน่งพิเศษ ใช้ `python install.py --python "<พาธ Python ของ OmniVoice>" --model "<โฟลเดอร์โมเดล>"` หรือกำหนด `OMNIVOICE_PYTHON` และ `OMNIVOICE_MODEL` ก่อนติดตั้ง
- หากยังไม่มีรุ่นที่ใช้ได้ ระบบจะสร้างสภาพแวดล้อมแยกใน `~/.workshop-marketing-1` รองรับ CPU ใช้ Chrome หรือ Edge ในเครื่อง หรือดาวน์โหลด Chromium เมื่อไม่มี ตรวจความพร้อมภายหลังด้วย `python install.py --check`
- เมื่อใช้ Codex CLI ที่รองรับปลั๊กอิน ตัวติดตั้งลงทะเบียน `workshop-codex-for-marketing-1@metafxclub-workshops` และตรวจสถานะ ถ้าไม่มีคำสั่งปลั๊กอินจะติดตั้งเป็นสกิลเดียวใน `~/.agents/skills/workshop-1` แทน ถ้ารายการยังไม่ปรากฏให้เริ่มแชตใหม่
- ในแชตติดตั้งให้อ่าน [SKILL.md](plugins/workshop-codex-for-marketing-1/skills/workshop-1/SKILL.md) และแสดงภาพรวมพร้อมตัวอย่างเสียงก่อนถามเรื่องทันที ชุดนี้ให้คุยกับ Codex โดยตรง ไม่ต้องเปิดแพลตฟอร์มอื่น

### อัปเดตจากรุ่นก่อนหน้า

บอก Codex ว่า “อัปเดต Workshop Codex for Marketing - 1 จาก GitHub เป็นรุ่นล่าสุดตาม AGENTS.md แล้วแสดงตาราง M1–M7 ในแชต” ให้อัปเดตจากโฟลเดอร์เดิมด้วย git pull --ff-only เมื่อไม่มีงานค้าง จากนั้นรัน install.py อีกครั้ง ระบบใช้ OmniVoice เดิมและเก็บไฟล์งานเดิมไว้ ตัวติดตั้งจะแสดงตารางพร้อมตัวอย่างทันที เปิดแชตใหม่เมื่อต้องการเรียกสกิลรุ่นล่าสุดด้วยชื่อ

### ทดลอง M2 จากบทและแผนที่จัดฉากไว้แล้ว

บน Windows หลังติดตั้งเสร็จ ใช้ PowerShell ในโฟลเดอร์รีโป

```powershell
$skill = "plugins/workshop-codex-for-marketing-1/skills/workshop-1"
$project = Join-Path $HOME ("workshop-town-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $project
python -B -X utf8 "$skill/scripts/sources.py" select M2 --project "$project" --story
Copy-Item "$skill/examples/town/story.json" "$project/story.json"
python -B -X utf8 "$skill/scripts/workshop.py" prepare "$project/story.json"
Copy-Item "$skill/examples/town/plan.json" "$project/native/town/plan.json"
python -B -X utf8 "$skill/scripts/workshop.py" render "$project/story.json" --preview
```

สำหรับงานใหม่ บอก Codex ว่าเลือกภาพไหนและให้หัวข้อสั้น ๆ ก็พอ Codex จะเปิดพรอมต์ วางบท และเขียนฉากตาม [คู่มือส่งต่องาน](plugins/workshop-codex-for-marketing-1/skills/workshop-1/references/directing.md) ก่อนเรนเดอร์ การเขียนบทใหม่ต้องปรับแผนให้ตรงกับเสียง โหมด preview ให้ไฟล์ 360 × 640 เมื่อสั่งผลิตจริงจะได้ film.mp4 ขนาด 1080 × 1920 พร้อม voices.wav, dialogue.srt และ timeline.json

[ประกาศสิทธิ์และที่มา](THIRD_PARTY_NOTICES.md)
