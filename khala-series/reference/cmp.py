# left: the user's video, right: the new puppet; same size of face on both sides
import cv2, json, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
R = '../orig/'; cap = cv2.VideoCapture(R + 'ref.mp4'); FS = json.load(open(R + 'faces.json'))
ROW = [('LAAL WALI', 9390, 0), ('HARI AMMI', 7209, 12), ('JAAMUNI WALI', 14697, 24), ('PEELI WALI', 6768, 36), ('NEELI PAGRI WALA', 12372, 48), ('KHALA', 1374, 144)]
NEW = {0: (.497, .525, .450), 12: (.500, .525, .440), 24: (.497, .535, .450), 36: (.497, .525, .430), 48: (.497, .60, .480), 144: (.497, .60, .535)}  # face centre and height in the new pictures
W, H = 620, 470; font = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
def cut(im, cx, cy, h, k=2.15):  # never beyond the edge of the picture
    ih, iw = im.shape[:2]; s = max(H / (h * k), H / ih, W / iw); cw, ch = W / s, H / s; x0 = np.clip(cx - cw / 2, 0, iw - cw); y0 = np.clip(cy - ch * .52, 0, ih - ch); M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def sheet(rows, out):
    S = Image.new('RGB', (W * 2 + 30, 70 + (H + 64) * len(rows)), (16, 16, 20)); d = ImageDraw.Draw(S); d.text((10 + W / 2, 38), 'TUMHARI VIDEO', font=font(32), fill=(255, 205, 90), anchor='mm'); d.text((20 + W * 1.5, 38), 'NAYA (BLENDER)', font=font(32), fill=(120, 220, 255), anchor='mm')
    for i, (n, f, g) in enumerate(rows):
        cap.set(1, f); a = cap.read()[1]
        if f == 12372: c, h = (217, 94), 44
        else: q = min((x for x in FS if x['h'] > 60), key=lambda x: abs(x['f'] - f)); c, h = q['c'], q['h']
        b = cv2.imread(f'big/f{g:05d}.jpg'); x, y, hh = NEW[g]; y0 = 70 + i * (H + 64)
        S.paste(Image.fromarray(cut(a, c[0], c[1], h)[..., ::-1]), (10, y0)); S.paste(Image.fromarray(cut(b, x * b.shape[1], y * b.shape[0], hh * b.shape[0])[..., ::-1]), (20 + W, y0)); d.text((15 + W, y0 + H + 28), n, font=font(30), fill=(240, 240, 240), anchor='mm')
    S.save(out, quality=93)
sheet(ROW[:3], 'big/milaan-1.jpg'); sheet(ROW[3:], 'big/milaan-2.jpg')

def roles(out, xs):  # the group with the part each one plays
    im = Image.fromarray(cv2.imread('big/f00168.jpg')[..., ::-1]); w, h = im.size; S = Image.new('RGB', (w, h + 130), (16, 16, 20)); S.paste(im, (0, 0)); d = ImageDraw.Draw(S)
    for (n, c), x in zip([('ABBU', (130, 170, 240)), ('PHUPPI', (214, 130, 220)), ('INAYA', (255, 110, 90)), ('ZARA', (245, 190, 80)), ('AMMI', (110, 215, 150)), ('KHALA', (190, 205, 225))], xs): d.text((x * w, h + 62), n, font=font(29), fill=c, anchor='mm')
    S.save(out, quality=94)
if len(sys.argv) > 1: roles('big/roles.jpg', [float(a) for a in sys.argv[1].split(',')])
