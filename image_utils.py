from PIL import Image


def manual_resize_nearest(pil_img, new_w, new_h):
  src = pil_img.convert('RGBA')
  src_w, src_h = src.size
  dst = Image.new('RGBA', (new_w, new_h))
  src_px = src.load()
  dst_px = dst.load()
  for y in range(new_h):
    sy = int(y * src_h / new_h)
    if sy >= src_h:
      sy = src_h - 1
    for x in range(new_w):
      sx = int(x * src_w / new_w)
      if sx >= src_w:
        sx = src_w - 1
      dst_px[x, y] = src_px[sx, sy]
  return dst


def manual_box_blur(pil_img, radius=1):
  src = pil_img.convert('RGBA')
  w, h = src.size
  src_px = src.load()
  dst = Image.new('RGBA', (w, h))
  dst_px = dst.load()
  kr = int(max(0, radius))
  for y in range(h):
    y0 = max(0, y - kr)
    y1 = min(h - 1, y + kr)
    for x in range(w):
      x0 = max(0, x - kr)
      x1 = min(w - 1, x + kr)
      r_tot = g_tot = b_tot = a_tot = count = 0
      for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
          r, g, b, a = src_px[xx, yy]
          r_tot += r
          g_tot += g
          b_tot += b
          a_tot += a
          count += 1
      dst_px[x, y] = (r_tot // count, g_tot // count, b_tot // count, a_tot // count)
  return dst
