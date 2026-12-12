import os,re,json,hashlib,sqlite3,ipaddress,socket
from urllib.parse import urljoin,urlparse,quote
from urllib.request import Request,urlopen
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
ROOT=os.path.dirname(__file__); DB=os.path.join(os.environ.get('DATA_DIR',ROOT),'cache.sqlite3')
con=sqlite3.connect(DB);con.execute('create table if not exists translations (k text primary key, content text)');con.commit();con.close()
def safe_url(url):
 p=urlparse(url)
 if p.scheme not in ('http','https') or not p.hostname or p.username or p.password:raise ValueError('URL không hợp lệ')
 for item in socket.getaddrinfo(p.hostname,None):
  if not ipaddress.ip_address(item[4][0]).is_global:raise ValueError('Không cho phép địa chỉ mạng nội bộ')
 return url
def extract(url):
 safe_url(url)
 req=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; StoryReader/1.0)'})
 with urlopen(req,timeout=15) as r:
  final=r.geturl();safe_url(final)
  if 'text/html' not in r.headers.get('Content-Type','text/html'):raise ValueError('Link không phải trang HTML')
  html=r.read(2_000_000).decode('utf-8','replace')
 soup=BeautifulSoup(html,'html.parser')
 for tag in soup.select('script,style,nav,footer,header,aside,form,iframe,.ads,.advertisement'):tag.decompose()
 title=(soup.title.get_text(' ',strip=True) if soup.title else 'Chương truyện')
 main=next((soup.select_one(s) for s in ['#chaptercontent','.chapter-content','#chapter-content','.read-content','.entry-content','article','main'] if soup.select_one(s)),soup.body or soup)
 content=main.get_text('\n',strip=True)
 content=re.sub(r'\n{3,}','\n\n',content)[:120000]
 if re.search(r'/read/\d+/end\.html$',urlparse(url).path):return {'title':'Đã hết chương hiện có','text':'','next':[],'url':url,'ended':True}
 links=[]
 for a in soup.select('a[href]'):
  text=a.get_text(' ',strip=True)
  href=urljoin(url,a.get('href',''))
  if href.startswith(('https://','http://')) and re.search(r'下一|tiếp|next|下一章|下章|sau|→|»',text,re.I):links.append({'label':text[:60],'url':href})
 # Site-specific fallback: ixdzs8 numbered chapters. Only used if the actual next link is absent.
 if not links and urlparse(url).hostname=='ixdzs8.com':
  match=re.fullmatch(r'/read/(\d+)/p(\d+)\.html',urlparse(url).path)
  if match:links.append({'label':'Chương tiếp theo (dự đoán, cần kiểm tra)','url':f'https://ixdzs8.com/read/{match.group(1)}/p{int(match.group(2))+1}.html'})
 return {'title':title,'text':content,'next':links[:12],'url':url}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=ROOT,**kw)
 def send_json(self,obj,status=200):
  data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_POST(self):
  if self.path not in ('/api/extract','/api/cache'):return self.send_json({'error':'Not found'},404)
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n>300000 or n<1:raise ValueError('Dữ liệu quá lớn hoặc trống')
   d=json.loads(self.rfile.read(n))
   if self.path=='/api/extract':result=extract(d['url'])
   else:
    k=hashlib.sha256((d['url']+'|'+d.get('mode','detail')+'|'+d.get('model','')).encode()).hexdigest()
    with sqlite3.connect(DB) as c:
     if 'content' in d:
      if len(d['content'])>500000:raise ValueError('Bản dịch quá dài')
      c.execute('insert or replace into translations values (?,?)',(k,d['content']));result={'saved':True}
     else:
      row=c.execute('select content from translations where k=?',(k,)).fetchone();result={'content':row[0] if row else None}
   self.send_json(result)
  except Exception as e:self.send_json({'error':str(e)},400)
if __name__=='__main__':
 port=int(os.environ.get('PORT','8765'));host='0.0.0.0' if os.environ.get('PORT') else '127.0.0.1';print(f'Mở http://{host}:{port}');ThreadingHTTPServer((host,port),Handler).serve_forever()
