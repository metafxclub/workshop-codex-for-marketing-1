"""Run with the workshop visual Python. Optional --board rebuilds the student gallery."""
from pathlib import Path
import argparse,sys
from playwright.sync_api import sync_playwright
SKILL=Path(__file__).resolve().parents[1]/'plugins/workshop-codex-for-marketing-1/skills/workshop-1'
sys.path.insert(0,str(SKILL/'scripts'))
from setup import CONFIG,read
from workshop import menu_rows

def poster(pg,folder):
    pg.add_style_tag(content="""
    body{width:1300px;background:#0e1b29}
    main{padding:46px;max-width:none}
    header,header span:last-child{font-size:19px;letter-spacing:2.4px}
    h1{font-size:52px;margin:26px 0 4px;line-height:1.26}
    main>p{font-size:26px;color:#d9e3e8}
    .layout{display:block;margin-top:30px}
    aside,nav,.card[aria-pressed=true] .row:after{display:none}
    .cards{grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
    .card,.card[aria-pressed=true]{background:#1b3043;border:none;border-radius:18px;cursor:auto}
    .card:nth-child(even) i{background:var(--mint)}
    .row{padding:16px 18px;gap:14px;font-size:29px}
    i{font:bold 23px/1.15 Arial;padding:8px 10px;border-radius:7px}
    figure{height:399px;aspect-ratio:auto}
    figure.duo img{object-position:center}
    #imageM2 img{object-position:center 24%}
    #imageM4 img{object-position:center 29%}
    .desc{padding:15px 19px 17px;font-size:23px;line-height:1.48;color:#e3ecf0}
    .fits{display:none}
    #imageM7{grid-template-columns:56% 1fr;align-items:center}
    #imageM7 .row{padding:46px 32px 0;font-size:35px}
    #imageM7 figure{height:auto}
    #imageM7 .desc{padding:16px 32px 36px;font-size:26px;align-self:start}
    #imageM7 .fits{display:block;font-size:22px;margin-top:23px;padding-top:18px;border-top:1px solid #426076}
    #imageM7 .fits:before{content:""}
    footer{font-size:23px;color:var(--mint);border-top:1px solid var(--line);padding-top:22px;margin-top:30px}
    """)
    pg.evaluate("""()=>{
      document.querySelector('main>p').textContent='เลือกรหัสเดียวใช้ทั้งภาพและวิธีเล่า หรือสลับกันได้ เช่น “ใช้ภาพ M7 เล่าแบบ M2”';
      document.querySelector('#imageM7 .fits').textContent='ลองสั่ง “เลือก M7 เรื่องลิฟต์สีแดง”';
      document.activeElement.blur();
    }""")
    pg.mouse.move(0,0)
    pg.locator('main').screenshot(path=folder/'board.jpg',quality=94,type='jpeg')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--board',action='store_true')
    parser.add_argument('--screens',type=Path)
    args=parser.parse_args()
    folder=SKILL/'assets/gallery'
    codes=list(menu_rows())
    assert codes==[f'M{i}' for i in range(1,8)]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=read(CONFIG)['browser'],headless=True)
        for width in [1320,980,390]:
            pg=b.new_page(viewport={'width':width,'height':930})
            errors=[]
            pg.on('pageerror',lambda error:errors.append(str(error)))
            pg.goto((folder/'choose.html').as_uri())
            pg.evaluate('document.fonts.ready.then(()=>true)')
            assert pg.evaluate('[...document.images].every(i=>i.complete && i.naturalWidth>0)')
            for kind in ('images','stories'):
                assert pg.locator('#'+kind+' .card').count()==7
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pg.locator('#imageM7').click()
            assert pg.locator('#writerCode').inner_text()=='M7'
            pg.locator('#subject').fill('ลิฟต์สีแดง')
            assert pg.locator('#command').input_value()=='$workshop-1 เลือก M7 หัวข้อ ลิฟต์สีแดง'
            if args.screens:
                args.screens.mkdir(exist_ok=True,parents=True)
                pg.screenshot(path=args.screens/f'picker-{width}.png',full_page=True)
            pg.locator('#match').click()
            pg.locator('#storyM2').click()
            assert pg.locator('#command').input_value()=='$workshop-1 ใช้ภาพ M7 เล่าเรื่องแบบ M2 หัวข้อ ลิฟต์สีแดง'
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pg.locator('#match').click()
            assert pg.locator('#writerCode').inner_text()=='M7'
            pg.evaluate("""codes=>{
              for (const image of codes) for (const writer of codes) {
                document.getElementById('image'+image).click()
                document.getElementById('story'+writer).click()
                if (document.getElementById('command').value !== '$workshop-1 ใช้ภาพ '+image+' เล่าเรื่องแบบ '+writer+' หัวข้อ ลิฟต์สีแดง')
                  throw Error(image+' '+writer)
              }
            }""",codes)
            assert not errors,errors
            if width==1320 and args.board:
                pg.locator('#tabImage').click()
                poster(pg,folder)
            print('OK',width,'px',len(codes)**2,'pairs')
            pg.close()
        b.close()
if __name__=='__main__':main()
