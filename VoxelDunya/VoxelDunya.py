import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
import sys
import math
from PIL import Image

# 1. Küp Tanımları
vertices = (
    (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5), (-0.5, -0.5, -0.5),
    (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, -0.5, 0.5), (-0.5, 0.5, 0.5)
)
surfaces = ((0, 1, 2, 3), (3, 2, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (1, 5, 7, 2), (4, 0, 3, 6))
tex_coords = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
normals = (
    (0, 0, -1),  # Arka yüz
    (-1, 0, 0),  # Sol yüz
    (0, 0, 1),   # Ön yüz
    (1, 0, 0),   # Sağ yüz
    (0, 1, 0),   # Üst yüz
    (0, -1, 0)   # Alt yüz
)

# 2. Kamera ve Kontrol
# 2. Kamera ve Kontrol
cam_pos = [0.0, 1.5, 0.0]  # Z'yi 5.0'dan 0.0'a aldık
cam_front = [0.0, 0.0, -1.0]
cam_up = [0.0, 1.0, 0.0]
yaw, pitch = -90.0, 0.0
last_x, last_y = 400, 300
first_mouse = True
y_velocity = 0.0
gravity = -0.005


def load_texture(path):
    img = Image.open(path).convert("RGBA")
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img.tobytes())
    return tex_id


def mouse_callback(window, xpos, ypos):
    global yaw, pitch, last_x, last_y, first_mouse, cam_front
    if first_mouse: last_x, last_y, first_mouse = xpos, ypos, False
    xoffset, yoffset = xpos - last_x, last_y - ypos
    last_x, last_y = xpos, ypos
    yaw += xoffset * 0.1
    pitch += yoffset * 0.1
    pitch = max(min(pitch, 89.0), -89.0)
    front = [math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
             math.sin(math.radians(pitch)),
             math.sin(math.radians(yaw)) * math.cos(math.radians(pitch))]
    length = math.sqrt(sum(i ** 2 for i in front))
    cam_front = [i / length for i in front]


def process_input(window):
    global cam_pos, y_velocity
    speed = 0.12
    # ESC tuşu kontrolü (Sıkışmayı engellemek için doğrudan buraya aldık)
    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    right = [cam_front[1] * cam_up[2] - cam_front[2] * cam_up[1], 0,
             cam_front[0] * cam_up[1] - cam_front[1] * cam_up[0]]
    speed = 0.1  # Senin hızın

    # --- W TUŞU (İleri) ---
    if glfw.get_key(window, glfw.KEY_W) == glfw.PRESS:
        next_x = cam_pos[0] + cam_front[0] * speed
        next_z = cam_pos[2] + cam_front[2] * speed
        if not is_colliding(next_x, next_z) and -9.5 < next_x < 9.5 and -9.5 < next_z < 9.5:
            cam_pos[0], cam_pos[2] = next_x, next_z

    # --- S TUŞU (Geri) ---
    if glfw.get_key(window, glfw.KEY_S) == glfw.PRESS:
        next_x = cam_pos[0] - cam_front[0] * speed
        next_z = cam_pos[2] - cam_front[2] * speed
        if not is_colliding(next_x, next_z) and -9.5 < next_x < 9.5 and -9.5 < next_z < 9.5:
            cam_pos[0], cam_pos[2] = next_x, next_z

    # --- A TUŞU (Sol) ---
    if glfw.get_key(window, glfw.KEY_A) == glfw.PRESS:
        next_x = cam_pos[0] - right[0] * speed
        next_z = cam_pos[2] - right[2] * speed
        if not is_colliding(next_x, next_z) and -9.5 < next_x < 9.5 and -9.5 < next_z < 9.5:
            cam_pos[0], cam_pos[2] = next_x, next_z

    # --- D TUŞU (Sağ) ---
    if glfw.get_key(window, glfw.KEY_D) == glfw.PRESS:
        next_x = cam_pos[0] + right[0] * speed
        next_z = cam_pos[2] + right[2] * speed
        if not is_colliding(next_x, next_z) and -9.5 < next_x < 9.5 and -9.5 < next_z < 9.5:
            cam_pos[0], cam_pos[2] = next_x, next_z

    # --- SPACE TUŞU (Zıplama) ---
    terrain_height_now = math.sin(cam_pos[0] * 0.4) * math.cos(cam_pos[2] * 0.4)
    on_ground = cam_pos[1] <= terrain_height_now + 1.55
    if glfw.get_key(window, glfw.KEY_SPACE) == glfw.PRESS and on_ground:
        y_velocity = 0.15


def draw_cube():
    glBegin(GL_QUADS)
    for i, surf in enumerate(surfaces):
        # Işığın hesaplanabilmesi için bu yüzeyin dışarıya doğru yönünü veriyoruz
        glNormal3fv(normals[i])
        for j, vert in enumerate(surf):
            glTexCoord2fv(tex_coords[j])
            glVertex3fv(vertices[vert])
    glEnd()


def draw_tree(x, y, z):
    global grass_tex, wood_tex

    # --- GÖVDE (3 Blok Odun) ---
    glBindTexture(GL_TEXTURE_2D, wood_tex)
    glColor3f(1.0, 1.0, 1.0)  # Resmin orijinal rengi
    for i in range(3):
        glPushMatrix()
        glTranslatef(x, y + i, z)
        draw_cube()
        glPopMatrix()

    # --- YAPRAKLAR (Kenarlara Açılan Büyük Küp) ---
    glBindTexture(GL_TEXTURE_2D, grass_tex)
    glColor3f(0.0, 0.5, 0.0)  # Yeşil filtre

    # Ağacın 2. ve 3. yüksekliğindeki blokların etrafına 3x3'lük yaprak döşüyoruz
    for leaf_y in range(2, 4):  # Yükseklik: 2 katman yaprak
        for leaf_x in range(-1, 2):  # X ekseninde sol (-1), orta (0), sağ (1)
            for leaf_z in range(-1, 2):  # Z ekseninde arka (-1), orta (0), ön (1)
                glPushMatrix()
                glTranslatef(x + leaf_x, y + leaf_y, z + leaf_z)
                draw_cube()
                glPopMatrix()

    # En tepeye (4. seviyeye) şapka gibi tek bir yaprak koyarak sivriltiyoruz
    glPushMatrix()
    glTranslatef(x, y + 4, z)
    draw_cube()
    glPopMatrix()

    glColor3f(1.0, 1.0, 1.0)  # Rengi sıfırla (Çimenler bozulmasın)


# Bulut şekilleri: her bulut birkaç küpün offset listesiyle tanımlanır
CLOUD_SHAPES = [
    # Bulut 1 - geniş yatay
    [(0,0,0),(1,0,0),(2,0,0),(1,0,1),(1,0,-1),(0,0,1),(2,0,1)],
    # Bulut 2 - orta boy
    [(0,0,0),(1,0,0),(2,0,0),(0,0,1),(1,0,1),(1,1,0)],
    # Bulut 3 - küçük topak
    [(0,0,0),(1,0,0),(0,0,1),(1,0,1),(0,1,0),(1,1,0)],
    # Bulut 4 - uzun
    [(0,0,0),(1,0,0),(2,0,0),(3,0,0),(1,0,1),(2,0,1)],
]

# Bulut başlangıç pozisyonları (x offset, z offset)
CLOUD_OFFSETS = [
    (0.0,  0.0),
    (8.0,  5.0),
    (-6.0, 8.0),
    (4.0, -7.0),
    (-10.0, -3.0),
]

def draw_clouds(sky_intensity):
    """Bulutları kameranın etrafında, gökyüzünde çizer. Yavaşça sürüklenirler."""
    time_val = glfw.get_time()
    drift_speed = 0.3  # Sürüklenme hızı

    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)

    # Gündüz beyaz, gece gri-koyu
    brightness = 0.6 + sky_intensity * 0.4
    alpha = sky_intensity  # Gece bulutlar solar

    if alpha < 0.05:
        glEnable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        return

    glColor3f(brightness, brightness, brightness)

    for i, (ox, oz) in enumerate(CLOUD_OFFSETS):
        shape = CLOUD_SHAPES[i % len(CLOUD_SHAPES)]
        # Her bulut farklı hızda sürüklensin
        drift_x = math.sin(time_val * drift_speed * 0.1 + i) * 0.5
        drift_z = time_val * drift_speed * (0.4 + i * 0.08)

        cloud_x = cam_pos[0] + ox + drift_x
        cloud_z = cam_pos[2] + oz + (drift_z % 30.0) - 15.0
        cloud_y  = 12.0 + math.sin(i * 1.3) * 1.5  # Her bulut farklı yükseklikte

        for (bx, by, bz) in shape:
            glPushMatrix()
            glTranslatef(cloud_x + bx * 1.5,
                         cloud_y  + by * 0.6,
                         cloud_z  + bz * 1.5)
            glScalef(1.4, 0.5, 1.4)  # Yassı ve geniş bulut blokları
            draw_cube()
            glPopMatrix()

    glEnable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    glColor3f(1.0, 1.0, 1.0)


def draw_sun():
    global sun_tex

    glDisable(GL_LIGHTING)

    glPushMatrix()
    glTranslatef(15.0, 20.0, 7.5)

    # Güneş dokusunu aktif et
    glBindTexture(GL_TEXTURE_2D, sun_tex)

    # Rengi tamamen beyaza çekiyoruz ki, indirdiğin resmin kendi orijinal renkleri görünsün
    glColor3f(1.0, 1.0, 1.0)

    glScalef(2.0, 2.0, 2.0)
    draw_cube()
    glPopMatrix()

    glEnable(GL_LIGHTING)


def draw_torch(x, y, z):
    """Meşale: Uzun sap yerin içine gömülür, alev üstte görünür."""
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)

    # Sap çok uzun (2.5 birim) — alt kısmı yerin içinde kalır, üstü dışarı çıkar
    sap_uzunluk = 2.5
    # Merkezi y'nin biraz üstünde: zemin yüzeyinden 0.5 yukarıda merkez
    sap_merkez_y = y + 0.5

    # --- SAP ---
    glPushMatrix()
    glTranslatef(x, sap_merkez_y, z)
    glScalef(0.18, sap_uzunluk, 0.18)
    glColor3f(0.4, 0.25, 0.1)
    draw_cube()
    glPopMatrix()

    # --- ALEV (sapın üst ucunda) ---
    time_val = glfw.get_time()
    flicker = 1.0 + math.sin(time_val * 8.0) * 0.08
    alev_y = sap_merkez_y + sap_uzunluk / 2 + 0.12  # sapın tam tepesi

    glPushMatrix()
    glTranslatef(x, alev_y, z)
    glScalef(0.22 * flicker, 0.22 * flicker, 0.22 * flicker)
    r = 1.0
    g = 0.55 + math.sin(time_val * 10.0) * 0.1
    glColor3f(r, g, 0.0)
    draw_cube()
    glPopMatrix()

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glColor3f(1.0, 1.0, 1.0)


def draw_hud():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, 800, 0, 600, -1, 1)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)
    glDisable(GL_TEXTURE_2D)

    # Ayarlar
    num_slots = 5
    slot_size = 50
    spacing = 10
    start_x = 400 - ((num_slots * (slot_size + spacing)) / 2)  # Tam ortaya hizala
    y = 20

    for i in range(num_slots):
        x = start_x + (i * (slot_size + spacing))

        # 1. Slotun içi (Koyu gri)
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(x, y);
        glVertex2f(x + slot_size, y)
        glVertex2f(x + slot_size, y + slot_size);
        glVertex2f(x, y + slot_size)
        glEnd()

        # 2. Seçili slot için vurgu (Ortadaki slotu seçili gösterelim: i == 2)
        if i == 2:
            glColor3f(1.0, 1.0, 1.0)  # Beyaz çerçeve
            glLineWidth(3.0)
            glBegin(GL_LINE_LOOP)
            glVertex2f(x, y);
            glVertex2f(x + slot_size, y)
            glVertex2f(x + slot_size, y + slot_size);
            glVertex2f(x, y + slot_size)
            glEnd()
            glLineWidth(1.0)  # Kalınlığı geri al

            padding = 8
            glColor3f(0.3, 0.7, 0.3)  # Çimen bloğu rengi (yeşil)
            glBegin(GL_QUADS)
            glVertex2f(x + padding, y + padding)
            glVertex2f(x + slot_size - padding, y + padding)
            glVertex2f(x + slot_size - padding, y + slot_size - padding)
            glVertex2f(x + padding, y + slot_size - padding)
            glEnd()
            
        else:
            # Normal çerçeve (Açık gri)
            glColor3f(0.5, 0.5, 0.5)
            glBegin(GL_LINE_LOOP)
            glVertex2f(x, y);
            glVertex2f(x + slot_size, y)
            glVertex2f(x + slot_size, y + slot_size);
            glVertex2f(x, y + slot_size)
            glEnd()

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)




def draw_diamond():
    time_val = glfw.get_time()
    angle = time_val * 50.0
    hover_val = math.sin(time_val * 2.0) * 0.5

    glDisable(GL_TEXTURE_2D)

    glPushMatrix()

    # 1. Konum (Kameranın tam önünde, havada)
    glTranslatef(0.0, 2.5 + hover_val, -4.0)

    # 2. Döndürme (Sadece Y ekseninde)
    glRotatef(angle, 0.0, 1.0, 0.0)

    # Büyütme/Küçültme (Scaling) ve Pivot kaydırma satırlarını sildik!

    glColor3f(0.0, 1.0, 1.0)

    draw_cube()
    glPopMatrix()

    glEnable(GL_TEXTURE_2D)
    glColor3f(1.0, 1.0, 1.0)


def is_colliding(x, z):
    # En yakın ağaç koordinatını bul (Ağaçların 8'in katlarında olduğunu biliyoruz)
    tree_x = round(x / 8) * 8
    tree_z = round(z / 8) * 8

    # Başlangıç noktasını (0,0) ağaç olarak sayma
    if tree_x == 0 and tree_z == 0:
        return False

    # Ağaç gövdesi: 3 blok yüksekliğinde, 0.7 yarıçaplı silindir çarpışma
    if abs(x - tree_x) < 0.7 and abs(z - tree_z) < 0.7:
        return True

    # Yaprak bloklarına da çarpışma (ağaç etrafı 1 blok mesafe)
    for lx in range(-1, 2):
        for lz in range(-1, 2):
            leaf_x = tree_x + lx
            leaf_z = tree_z + lz
            if abs(x - leaf_x) < 0.55 and abs(z - leaf_z) < 0.55:
                return True

    return False






def main():
    if not glfw.init(): return
    window = glfw.create_window(1200, 900, "Minecraft", None, None)
    glfw.make_context_current(window)
    glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)
    glfw.set_cursor_pos_callback(window, mouse_callback)
    glfw.swap_interval(1)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)

    # Sis ayarları
    glEnable(GL_FOG)
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glFogfv(GL_FOG_COLOR, (0.5, 0.7, 1.0, 1.0))
    glFogf(GL_FOG_DENSITY, 0.35)
    glFogf(GL_FOG_START, 10.0)
    glFogf(GL_FOG_END, 50.0)

    # --- IŞIKLANDIRMA (GÜNEŞ) AYARLARI ---
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glEnable(GL_NORMALIZE)  # Boyut değişimlerinde ışığın bozulmasını engeller

    # Işık Değerleri
    ambient_light = [0.2, 0.2, 0.2, 1.0]  # Gölgeleri iyice koyulaştırdık (0.4'tü)
    diffuse_light = [1.0, 1.0, 1.0, 1.0]  # Güneş ışığını tam beyaza çektik

    glLightfv(GL_LIGHT0, GL_AMBIENT, ambient_light)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, diffuse_light)
    # ------------------------------------

    # --- MEŞALE IŞIĞI (GL_LIGHT1 - Point Light) ---
    glEnable(GL_LIGHT1)
    glLightfv(GL_LIGHT1, GL_AMBIENT,  [0.0, 0.0, 0.0, 1.0])
    glLightfv(GL_LIGHT1, GL_DIFFUSE,  [1.0, 0.6, 0.1, 1.0])  # Turuncu sıcak ışık
    glLightfv(GL_LIGHT1, GL_SPECULAR, [1.0, 0.5, 0.0, 1.0])
    # Sönümleme: uzaklaştıkça azalsın (realistic point light)
    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION,  0.5)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION,    0.2)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, 0.05)
    # ----------------------------------------------


    global grass_tex, wood_tex, sun_tex
    grass_tex = load_texture("Grass.jpg")
    wood_tex = load_texture("wood.png")
    sun_tex = load_texture("sun.jpg")

    # 1. Bir liste ID'si oluştur (Döngüden önce, bir kere çalışacak)
    cube_list = glGenLists(1)
    glNewList(cube_list, GL_COMPILE)
    # draw_cube fonksiyonunun içindeki kodları buraya yapıştır (veya draw_cube()'u çağır)
    draw_cube()
    glEndList()



    while not glfw.window_should_close(window):
        process_input(window)  # Kullanıcı girişlerini al

        global y_velocity, cam_pos
        # Araziye yapışma ve Yerçekimi mantığı
        terrain_height = math.sin(cam_pos[0] * 0.4) * math.cos(cam_pos[2] * 0.4)

        y_velocity += gravity
        cam_pos[1] += y_velocity

        if cam_pos[1] < terrain_height + 1.5:
            cam_pos[1] = terrain_height + 1.5
            y_velocity = 0.0
        # ------------------------

        glClearColor(0.5, 0.7, 1.0, 1.0)  # Gökyüzü rengi
        # --- ZAMAN DÖNGÜSÜ (Atmosfer) ---
        # 0'dan 1'e kadar zaman geçsin
        time = glfw.get_time() * 0.1
        # Sinüs dalgası ile gökyüzü rengini mavi ve lacivert arasında değiştir
        sky_intensity = (math.sin(time) + 1) / 2
        r, g, b = 0.4 * sky_intensity, 0.6 * sky_intensity, 0.9 * sky_intensity

        glClearColor(r, g, b, 1.0)
        # --------------------------------

        # --- GECE/GÜNDÜZ IŞIK GÜNCELLEMESI ---
        # sky_intensity: 1.0 = tam gündüz, 0.0 = tam gece
        sun_power   = max(0.05, sky_intensity)         # Güneş gündüz tam, gece neredeyse sıfır
        torch_power = max(0.0, 1.0 - sky_intensity)    # Meşale gece tam, gündüz sönük

        # GL_LIGHT0 (güneş) gücünü güncelle
        glLightfv(GL_LIGHT0, GL_AMBIENT,  [sun_power * 0.2, sun_power * 0.2, sun_power * 0.2, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE,  [sun_power, sun_power, sun_power, 1.0])

        # GL_LIGHT1 (meşale) gücünü güncelle — gece olunca kızmaya başlar
        glLightfv(GL_LIGHT1, GL_DIFFUSE,  [torch_power * 1.0, torch_power * 0.6, torch_power * 0.1, 1.0])

        # Sis rengini gece/gündüze göre güncelle
        fog_r = 0.5 * sky_intensity
        fog_g = 0.7 * sky_intensity
        fog_b = max(0.05, 1.0 * sky_intensity)
        glFogfv(GL_FOG_COLOR, (fog_r, fog_g, fog_b, 1.0))
        # -------------------------------------
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        target = [cam_pos[i] + cam_front[i] for i in range(3)]
        gluPerspective(45, 800 / 600, 0.1, 50.0)
        gluLookAt(cam_pos[0], cam_pos[1], cam_pos[2], target[0], target[1], target[2], 0, 1, 0)
        glLightfv(GL_LIGHT0, GL_POSITION, [1.0, 1.5, 0.5, 0.0])

        # --- MEŞALE POZİSYONLARI (ağaçların yanına yerleştir) ---
        torch_positions = [
            (4.0, 0.0, 0.0),   # Doğu
            (-4.0, 0.0, 0.0),  # Batı
            (0.0, 0.0, 4.0),   # Kuzey
            (0.0, 0.0, -4.0),  # Güney
        ]
        # Kameraya en yakın meşalenin ışığını aktiflestir
        closest_torch = min(torch_positions,
            key=lambda t: (cam_pos[0]-t[0])**2 + (cam_pos[2]-t[2])**2)
        tx, ty, tz = closest_torch
        terrain_at_torch = math.sin(tx * 0.4) * math.cos(tz * 0.4)
        torch_y = terrain_at_torch - 0.5
        glLightfv(GL_LIGHT1, GL_POSITION, [tx, torch_y + 0.6, tz, 1.0])  # w=1 → point light

        # Görsel meşaleleri çiz
        for tx2, _, tz2 in torch_positions:
            terrain_at = math.sin(tx2 * 0.4) * math.cos(tz2 * 0.4)
            draw_torch(tx2, terrain_at - 0.5, tz2)  # zemin bloğunun üstüne otur
        # --------------------------------------------------------
        # Işık konumunun hemen altına güneşi çizdiriyoruz
        draw_sun()
        draw_clouds(sky_intensity)
        draw_diamond()

        # Alanı -10 ile 10'a düşürdük (Performans için)
        # --- DOĞAL ARAZİ ÜRETİMİ ---
        # --- DOĞAL ARAZİ VE AĞAÇLAR ---
        for x in range(-10, 10):
            for z in range(-10, 10):
                y_pos = math.sin(x * 0.4) * math.cos(z * 0.4)

                # Zemin çizimi
                glPushMatrix()
                glTranslatef(x, y_pos - 1.5, z)

                glBindTexture(GL_TEXTURE_2D, grass_tex)

                # Yükseklik bazlı renk (Zirveler gri, ovalar yeşil)
                if y_pos > 0.4:
                    glColor3f(0.7, 0.7, 0.7)  # Taş/Zirve rengi
                else:
                    glColor3f(0.3, 0.7, 0.3)  # Çimen rengi

                glCallList(cube_list)
                glColor3f(1.0, 1.0, 1.0)  # Rengi sıfırla
                glPopMatrix()

                # Ağaç dikme (Sadece belirli noktalara)
                # --- AĞAÇ DİKME (Daha seyrek ve rastgele bir dağılım) ---
                # Sadece x'in 7'ye VE z'nin 5'e tam bölündüğü çok nadir noktalarda ağaç çıkar
                if x % 8 == 0 and z % 8 == 0 and (x != 0 or z != 0):
                    draw_tree(x, y_pos - 0.5, z)
        draw_hud()
        glfw.swap_buffers(window)
        glfw.poll_events()  # Giriş sinyallerini burada işliyoruz
    glfw.terminate()


if __name__ == "__main__":
    main()