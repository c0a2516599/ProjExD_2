import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内ならTrue、画面外ならFalse   
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数：画面Surface
    戻り値：なし
    ゲームオーバー画面の表示
    """
    gameover_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(gameover_img, (0, 0, 0), (0, 0, WIDTH, HEIGHT))  # 画面全体の黒い四角
    gameover_img.set_alpha(200)  # 透明にする
    fonto = pg.font.Font(None, 70)  # フォントサイズを設定
    txt = fonto.render("Game Over", True, (255, 255, 255))  # 白字でGameoverと書かれたインスタンスを生成
    txt_rct = txt.get_rect()  # テキストのrectを取得
    txt_rct.center = WIDTH/2, HEIGHT/2  # 中心座標を設定
    gameover_img.blit(txt, txt_rct)  # 文字の描画
    kk2_img = pg.image.load("fig/8.png")  # こうかとんの画像をロード
    kkl_rct = kk2_img.get_rect()  # こうかとん画像のrectを取得
    kkl_rct.center = WIDTH/3, HEIGHT/2  # 中心座標を設定
    gameover_img.blit(kk2_img, kkl_rct)  # こうかとんの描画
    kkr_rct = kk2_img.get_rect()  # こうかとん画像のrectを取得
    kkr_rct.center = WIDTH*2/3, HEIGHT/2  # 中心座標を設定
    gameover_img.blit(kk2_img, kkr_rct)  # こうかとんの描画
    screen.blit(gameover_img, (0, 0))  # 画像の描画
    pg.display.update()  #画面を更新する
    time.sleep(5)  # プログラムの実行を5秒停止


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：爆弾Surfaceのリストbb_imgsと加速度リストbb_accs
    10段階程度の大きさを変えた爆弾Surfaceのリストと加速度のリスト
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)  # 半径10*rの赤い円
        bb_img.set_colorkey((0, 0, 0))  # 四隅の黒を透過
        bb_imgs.append(bb_img)  # 爆弾Surfaceリストに追加
    bb_accs = [a for a in range(1, 11)]  # 加速度のリスト作成
    return bb_imgs, bb_accs


def init_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    戻り値：移動量タプルをキー、こうかとんのSurfaceを値とする辞書
    移動方向に応じたこうかとんの画像を作成する
    """
    kk_img = pg.image.load("fig/3.png")
    kk_img_r = pg.transform.flip(kk_img, True, False)
    kk_dict = {
        ( 0,  0): pg.transform.rotozoom(kk_img, 0, 0.9),  # キー押下なし
        (+5,  0): pg.transform.rotozoom(kk_img_r, 0, 0.9),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 0.9),  # 右上
        ( 0, -5): pg.transform.rotozoom(kk_img, -90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        (-5,  0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),  # 左下
        ( 0, +5): pg.transform.rotozoom(kk_img_r, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 0.9)   # 右下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 半径10の赤い円
    bb_img.set_colorkey((0, 0, 0))  # 四隅の黒を透過
    bb_rct = bb_img.get_rect()  #爆弾rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期座標
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    bb_imgs, bb_accs = init_bb_imgs()  # 爆弾Surfaceと加速度のリスト
    kk_imgs = init_kk_imgs()  # 移動方向に応じたこうかとんの画像リスト
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        avx = vx*bb_accs[min(tmr//500, 9)]  # 時間に応じて横方向の移動速度上昇
        avy = vy*bb_accs[min(tmr//500, 9)]  # 時間に応じて縦方向の移動速度上昇
        bb_img = bb_imgs[min(tmr//500, 9)]  # 時間に応じて画像拡大
        bb_rct.width = bb_img.get_rect().width  # width属性を更新する
        bb_rct.height = bb_img.get_rect().height  # height属性を更新する

        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾がぶつかったら
            gameover(screen)
            return  # ゲームオーバー
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_img = kk_imgs[tuple(sum_mv)]  # 方向に応じた画像変更
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 横か縦のどちらかがはみ出していたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す
        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(avx, avy)  # 爆弾の移動
        yoko, tate = check_bound(bb_rct)  # 横縦受け取り
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1  # vxの符号を反転
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1  # vxの符号を反転
        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
