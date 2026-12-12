# Sozly · ไทย

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

Sozly แปลข้อความบนหน้าจอได้แม้จะคัดลอกไม่ได้ เมื่อดาวน์โหลดชุดภาษาแล้วก็แปลได้โดยไม่ต้องเชื่อมต่ออินเทอร์เน็ต

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

คลิกหนึ่งครั้งเพื่อเลือกคำหรือดับเบิลคลิกเพื่อเลือกประโยค หากต้องการเลือกหลายบรรทัด ให้ลากเมาส์ลงในคอลัมน์เดียวกัน

กด Esc เพื่อออกจากโหมดเลือกข้อความ

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

ติดตั้งโปรแกรมที่จำเป็นตามคำแนะนำใน [INSTALL.md](../../INSTALL.md) แล้วเรียกใช้คำสั่งต่อไปนี้ในโฟลเดอร์ของโครงการเพื่อแปลระหว่างภาษาอังกฤษกับภาษาไทยได้ทั้งสองทิศทาง

```sh
python3 sozly.py setup --pair en-th --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[เสนอการแก้ไข](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
