import pygame as pg
import sqlite3 as sql
import json
from urllib.request import urlopen
from datetime import datetime, timedelta
import statistics

# colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
LIME = (50, 205, 50)
GREY = (220, 220, 220)

pg.init()

# initialise screen
size = (1050, 725)
screen = pg.display.set_mode(size)
pg.display.set_caption("My Game")

# fonts
font = pg.font.SysFont('Calibri', 25, True, False)
title_font = pg.font.SysFont('Calibri', 80, True, False)
option_font = pg.font.SysFont('Calibri', 60, True, False)
efont = pg.font.SysFont('Calibri', 40, True, False)
sign_font = pg.font.SysFont('Calibri', 30, True, False)
clock = pg.time.Clock()

# sprites
titleimg = pg.transform.scale(pg.image.load("title.png"), (973, 115))
loginimg = pg.image.load("login.png")
signupimg = pg.image.load("signup.png")
weatherdataimg = pg.image.load("weatherdata.png")
enterlocationimg = pg.image.load("enterlocation.png")
backgroundimg = pg.transform.scale(pg.image.load("background.webp"), (1547, 725))
tick = pg.transform.scale(pg.image.load("tick.png"), (20, 20))

chr_error = pg.transform.scale(pg.image.load("missing_chr_error.png"), (574, 323))
username_error = pg.transform.scale(pg.image.load("username_error.png"), (574, 323))
username_error2 = pg.transform.scale(pg.image.load("no_username.png"), (574, 323))
pass_user_error = pg.transform.scale(pg.image.load("pass_user.png"), (574, 323))
data_confirmimg = pg.transform.scale(pg.image.load("data_confirm.png"), (574, 323))
nonnumber_error = pg.transform.scale(pg.image.load("errornonnumber.png"), (574, 323))
boundserror = pg.transform.scale(pg.image.load("boundserror.png"), (574, 323))
datainimg = pg.transform.scale(pg.image.load("datain.png"), (574, 323))
enterdatapls = pg.transform.scale(pg.image.load("enterdatapls.png"), (574, 323))
savedataimg = pg.transform.scale(pg.image.load("savedata.png"), (574, 323))

safeicon = pg.transform.scale(pg.image.load("safeicon.png"), (50, 50))
unsafeicon = pg.transform.scale(pg.image.load("unsafeicon.png"), (50, 50))

# global variables
menuSelect = 0
current_user = None
c_userID = None
current_latitude, current_longitude = None, None


def draw_button(screen, rect, base_color, hover_color, border_size):
    mouse_pos = pg.mouse.get_pos()
    if rect.collidepoint(mouse_pos):
        color = hover_color
        border_rect = pg.Rect(
            rect.x - 2 * border_size,
            rect.y - 2 * border_size,
            rect.width + 4 * border_size,
            rect.height + 4 * border_size
        )
        border_size += 4
    else:
        color = base_color
        border_rect = rect

    pg.draw.rect(screen, color, rect)
    pg.draw.rect(screen, BLACK, border_rect, border_size)


def close_database():
    global c, conn1
    try:
        c.close()
        conn1.close()
    except:
        pass


def connect_database():
    global c, conn1
    conn1 = sql.connect("dsl_ia3.db")
    c = conn1.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS userInfo(
            UserID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username VARCHAR(15) NOT NULL,
            Password VARCHAR(15) NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS entryInfo(
            EntryID INTEGER PRIMARY KEY AUTOINCREMENT,
            Longitude REAL,
            Latitude REAL,
            StartDate TEXT,
            MinTemp REAL,
            MaxTemp REAL,
            AvgTemp REAL,
            AvgVisibility INTEGER,
            MaxWindSpeed REAL,
            MaxWindDir INTEGER,
            MaxWindGust REAL,
            GustDir INTEGER,
            Safety TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS UserTableLink (
            UserID INTEGER,
            EntryID INTEGER,
            FOREIGN KEY(UserID) REFERENCES userInfo(UserID),
            FOREIGN KEY(EntryID) REFERENCES entryInfo(EntryID)
        )
    """)
    conn1.commit()


def data_input(field, x, y, w, h, color, text, active, inc, font1):
    input_box = pg.Rect(x, y, w, h)
    pg.draw.rect(screen, color, input_box, 2)
    input_text = font1.render(f"{field}: {text}", True, color)
    screen.blit(input_text, (x + inc, y + inc))
    if active:
        pg.draw.rect(screen, BLACK, input_box, 2)
    return input_box


def password_data_input(field, x, y, w, h, color, text, active, inc, font1, toggle):
    input_box = pg.Rect(x, y, w, h)
    pg.draw.rect(screen, color, input_box, 2)
    if toggle:
        input_text = font1.render(f"{field}: {'•' * len(text)}", True, color)
    else:
        input_text = font1.render(f"{field}: {text}", True, color)
    screen.blit(input_text, (x + inc, y + inc))
    if active:
        pg.draw.rect(screen, BLACK, input_box, 2)
    return input_box


def handle_text_input(event, active, text, lim):
    if active:
        if event.key == pg.K_RETURN:
            active = False
        elif event.key == pg.K_BACKSPACE:
            text = text[:-1]
        else:
            text += event.unicode
        if len(text) >= lim:
            text = text[:-1]
    return active, text


def make_active(variable):
    global active_list
    for key in active_list:
        active_list[key] = False
    if variable is not None:
        active_list[variable] = True


def all_inactive():
    return all(not active for active in active_list.values())


def is_float(value):
    try:
        float(value)
        return True
    except ValueError:
        return False


# game screens
def gameMenu():
    global menuSelect
    menu = True
    while menu:
        for event in pg.event.get():
            if event.type == pg.QUIT:  # quits program when closed
                pg.quit()
                quit()
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:  # switches screen if left mouse button is clicked
                    pos = pg.mouse.get_pos()
                    if log_in_rect.collidepoint(pos):
                        menu = False
                        menuSelect = 1
                    if sign_up_rect.collidepoint(pos):
                        menu = False
                        menuSelect = 2
                    if exitrect.collidepoint(pos):
                        pg.quit()  # exits the program
                        quit()

        screen.blit(backgroundimg, (0, 0))

        # game menu rectangles
        log_in_rect = pg.Rect(220, 280, 280, 130)
        draw_button(screen, log_in_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, log_in_rect, 4)

        sign_up_rect = pg.Rect(580, 280, 280, 130)
        draw_button(screen, sign_up_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, sign_up_rect, 4)

        exitrect = pg.Rect(900, 645, 120, 60)
        draw_button(screen, exitrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, exitrect, 4)

        # game menu text
        log_in_text = option_font.render("Log In", True, BLACK)
        sign_up_text = option_font.render("Sign Up", True, BLACK)
        text2 = efont.render(" 48-hour weather forecasts and safety", True, BLACK)
        text3 = efont.render(" recommendations based on real-time data", True, BLACK)
        exit_text = efont.render("Exit", True, BLACK)

        # render text
        screen.blit(log_in_text, [270, 310])
        screen.blit(sign_up_text, [610, 310])
        screen.blit(titleimg, [45, 50])
        screen.blit(text2, [150, 500])
        screen.blit(text3, [100, 540])
        screen.blit(exit_text, (920, 653))

        pg.display.flip()
        clock.tick(60)


def log_in_menu():
    global menuSelect, c_userID, active_list, c, conn1
    active_list = {"username_active": False, "password_active": False}
    connect_database()

    comparepasswords = False
    loginmenu = True
    username_text = ""
    password_text = ""
    strikes = 0
    counter, timetext = 30, "30"
    pg.time.set_timer(pg.USEREVENT, 1000)
    timertext = efont.render("", True, BLACK)
    error1 = 0
    error2 = 0
    timer = False
    time1 = 0
    showptoggle = True

    while loginmenu:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                close_database()
                pg.quit()
                quit()

            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pg.mouse.get_pos()
                    if usernamebox.collidepoint(pos):
                        make_active("username_active")
                    elif passwordbox.collidepoint(pos):
                        make_active("password_active")
                    elif enter_rect.collidepoint(pos) and username_text != "" and password_text != "":
                        make_active(None)
                        comparepasswords = True
                    elif spasswordbox.collidepoint(pos):
                        showptoggle = not showptoggle
                    else:
                        make_active(None)

                    if backrect.collidepoint(pos):
                        loginmenu = False
                        menuSelect = 0

            if event.type == pg.USEREVENT and timer:
                time1 = True
                counter -= 1
                if counter > 0:
                    timetext = str(counter).rjust(3)
                else:
                    timer = False
                    time1 = 2
                    strikes = 0
                    timertext = efont.render("", True, BLACK)

            if event.type == pg.KEYDOWN:
                active_list["username_active"], username_text = handle_text_input(
                    event, active_list["username_active"], username_text, 18
                )
                active_list["password_active"], password_text = handle_text_input(
                    event, active_list["password_active"], password_text, 18
                )

                if all_inactive():
                    if event.key == pg.K_b:
                        close_database()
                        loginmenu = False
                        menuSelect = 0

        screen.blit(backgroundimg, (0, 0))
        screen.blit(loginimg, (380, 50))

        username_color = LIME if active_list["username_active"] else BLACK
        password_color = LIME if active_list["password_active"] else BLACK

        draw_button(screen, pg.Rect(220, 250, 630, 90), WHITE, GREY, 3)
        usernamebox = data_input(
            "Username", 220, 250, 630, 90, username_color,
            username_text, active_list["username_active"], 20, efont
        )

        draw_button(screen, pg.Rect(220, 380, 630, 90), WHITE, GREY, 3)
        passwordbox = password_data_input(
            "Password", 220, 380, 630, 90, password_color,
            password_text, active_list["password_active"], 20, efont, showptoggle
        )

        if comparepasswords and username_text != "" and password_text != "":
            c.execute(
                "SELECT UserID, Password FROM userInfo WHERE Username = ?",
                (username_text,)
            )
            user_data = c.fetchone()

            if user_data:
                user_id, password = user_data
                if password_text == password:
                    loginmenu = False
                    menuSelect = 3
                    c_userID = user_id
                    close_database()
                else:
                    error2 = 1
                    password_text = ""
                    strikes += 1
                    comparepasswords = False
            else:
                error1 = 1
                username_text, password_text = "", ""
                comparepasswords = False

            if strikes >= 3:
                timer = True
                password_text = ""

        enter_rect = pg.Rect(450, 605, 200, 80)
        draw_button(screen, enter_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, enter_rect, 4)
        enter_text = efont.render("ENTER", True, BLACK)
        screen.blit(enter_text, (481, 623))

        pg.draw.rect(screen, WHITE, (431, 530, 240, 40))
        pg.draw.rect(screen, BLACK, (431, 530, 240, 40), 3)
        spassword_text = font.render("Hide password:", True, BLACK)
        screen.blit(spassword_text, (436, 535))
        spasswordbox = pg.draw.rect(screen, BLACK, (639, 538, 25, 25), 2)

        if showptoggle:
            screen.blit(tick, (641, 540))

        screen.blit(timertext, (280, 165))

        backrect = pg.Rect(10, 20, 185, 60)
        draw_button(screen, backrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, backrect, 4, 2)
        back_text = efont.render("BACK", True, BLACK)
        screen.blit(back_text, (45, 27))

        pg.display.flip()
        clock.tick(60)

def sign_up_menu():
    global menuSelect, active_list, c, conn1, c_userID

    connect_database()

    active_list = {
        "username_active": False,
        "password_active": False
    }

    username_text = ""
    password_text = ""

    # pop_ups
    error1 = 0
    error2 = 0
    confirm_data1 = 0
    showptoggle = True

    signupmenu = True
    sign_in = False
    sign_in2 = False

    while signupmenu:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()

            if event.type == pg.KEYDOWN:
                active_list["username_active"], username_text = handle_text_input(
                    event, active_list["username_active"], username_text, 12
                )
                active_list["password_active"], password_text = handle_text_input(
                    event, active_list["password_active"], password_text, 12
                )

                if all_inactive():
                    if event.key == pg.K_b:
                        close_database()
                        signupmenu = False
                        menuSelect = 0

                    elif event.key == pg.K_q:
                        close_database()
                        pg.quit()
                        quit()

            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pg.mouse.get_pos()

                    if usernamebox.collidepoint(pos):
                        make_active("username_active")

                    elif passwordbox.collidepoint(pos):
                        make_active("password_active")

                    elif spasswordbox.collidepoint(pos):
                        showptoggle = not showptoggle

                    else:
                        make_active(None)

                    if enter_rect.collidepoint(pos) and username_text != "" and password_text != "":
                        sign_in = True

                    if backrect.collidepoint(pos):
                        signupmenu = False
                        menuSelect = 0

        screen.blit(backgroundimg, (0, 0))
        screen.blit(signupimg, (350, 50))

        username_color = LIME if active_list["username_active"] else BLACK
        password_color = LIME if active_list["password_active"] else BLACK

        draw_button(screen, pg.Rect(220, 250, 630, 90), WHITE, GREY, 3)
        usernamebox = data_input(
            "Username", 220, 250, 630, 90,
            username_color, username_text,
            active_list["username_active"], 20, efont
        )

        draw_button(screen, pg.Rect(220, 380, 630, 90), WHITE, GREY, 3)
        passwordbox = password_data_input(
            "Password", 220, 380, 630, 90,
            password_color, password_text,
            active_list["password_active"], 20, efont, showptoggle
        )

        enter_rect = pg.Rect(450, 605, 200, 80)
        draw_button(screen, enter_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, enter_rect, 4)
        enter_text = efont.render("ENTER", True, BLACK)
        screen.blit(enter_text, (481, 623))

        # password toggle
        pg.draw.rect(screen, WHITE, (431, 530, 240, 40))
        pg.draw.rect(screen, BLACK, (431, 530, 240, 40), 3)
        spassword_text = font.render("Hide password:", True, BLACK)
        screen.blit(spassword_text, (436, 535))
        spasswordbox = pg.draw.rect(screen, BLACK, (639, 538, 25, 25), 2)

        if showptoggle:
            screen.blit(tick, (641, 540))

        if username_text != "" and password_text != "":
            sign_in2 = True

        if sign_in and sign_in2:
            c.execute("SELECT Username FROM userInfo WHERE Username = ?", (username_text,))
            user = c.fetchone()

            if user:
                error2 = 1
                sign_in = False
            else:
                has_lower = any(char.islower() for char in password_text)
                has_upper = any(char.isupper() for char in password_text)
                has_digit = any(char.isdigit() for char in password_text)

                if has_lower and has_upper and has_digit:
                    confirm_data1 = 1
                else:
                    error1 = 1
                    sign_in = False

        if error2 == 1:
            screen.blit(username_error, (245, 215))
            error2_close = pg.Rect(777, 215, 40, 40)
            if error2_close.collidepoint(pos):
                error2 = 2
        elif error2 == 2:
            del error2_close
            error2 = 0

        if error1 == 1:
            screen.blit(chr_error, (245, 215))
            error1_close = pg.Rect(777, 215, 40, 40)
            if error1_close.collidepoint(pos):
                error1 = 2
        elif error1 == 2:
            del error1_close
            error1 = 0

        if confirm_data1 == 1:
            screen.blit(data_confirmimg, (245, 215))
            confirm_data_rect = pg.Rect(330, 445, 195, 85)
            no_confirm_data_rect = pg.Rect(545, 445, 95, 85)

            if confirm_data_rect.collidepoint(pos):
                c.execute(
                    "INSERT INTO userInfo(Username, Password) VALUES (?, ?)",
                    (username_text, password_text)
                )
                c.execute(
                    "SELECT UserID FROM userInfo WHERE Username = ?",
                    (username_text,)
                )
                conn1.commit()
                userID = c.fetchone()

                if userID:
                    c_userID = userID[0]
                    c.close()
                    signupmenu = False
                    menuSelect = 3

            if no_confirm_data_rect.collidepoint(pos):
                confirm_data1 = 0
                sign_in = False
                sign_in2 = False

        backrect = pg.Rect(10, 20, 185, 60)
        draw_button(screen, backrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, backrect, 4, 2)
        back_text = efont.render("BACK", True, BLACK)
        screen.blit(back_text, (45, 27))

        pg.display.flip()
        clock.tick(60)

def home_screen():
    global menuSelect, current_user, c_userID, current_latitude, current_longitude

    connect_database()
    error1 = 0
    home = True

    while home:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_q:
                    pg.quit()
                    quit()

            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pg.mouse.get_pos()

                    if enterrect.collidepoint(pos):
                        home = False
                        menuSelect = 4

                    if displayrect.collidepoint(pos):
                        if current_latitude is not None and current_longitude is not None:
                            home = False
                            menuSelect = 5
                        else:
                            error1 = 1

                    if logoutrect.collidepoint(pos):
                        current_user = 0
                        home = False
                        menuSelect = 0

                    if exitrect.collidepoint(pos):
                        pg.quit()
                        quit()

        screen.blit(backgroundimg, (0, 0))

        enterrect = pg.Rect(150, 325, 360, 160)
        draw_button(screen, enterrect, WHITE, GREY, 2)

        displayrect = pg.Rect(575, 325, 360, 160)
        draw_button(screen, displayrect, WHITE, GREY, 2)

        exitrect = pg.Rect(900, 645, 120, 60)
        draw_button(screen, exitrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, exitrect, 4)
        exit_text = efont.render("Exit", True, BLACK)
        screen.blit(exit_text, (920, 653))

        logoutrect = pg.Rect(50, 645, 180, 60)
        draw_button(screen, logoutrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, logoutrect, 4)
        logout_text = efont.render("Log Out", True, BLACK)
        screen.blit(logout_text, (65, 653))

        screen.blit(titleimg, [45, 50])

        text1 = option_font.render("Submit", True, BLACK)
        text2 = option_font.render("Location", True, BLACK)
        text3 = option_font.render("Display", True, BLACK)
        text4 = option_font.render("Forecast", True, BLACK)

        screen.blit(text1, (220, 340))
        screen.blit(text2, (200, 405))
        screen.blit(text3, (650, 340))
        screen.blit(text4, (635, 405))

        # logged in as who code
        c.execute("SELECT Username FROM userInfo WHERE UserID = ?", (c_userID,))
        userData = c.fetchone()

        if userData:
            current_user = userData[0]

        if c_userID == 0:
            current_user = "Admin"

        xcoord = 500
        try:
            pass
        except TypeError:
            xcoord = 500

        xcoord = 500 - 10 * len(current_user)

        if error1 == 1:
            screen.blit(enterdatapls, (245, 215))
            error1_close = pg.Rect(777, 215, 40, 40)
            if error1_close.collidepoint(pos):
                error1 = 2
        elif error1 == 2:
            del error1_close
            error1 = 0

        who_user = efont.render(f"User: {current_user}", True, BLACK)
        screen.blit(who_user, (xcoord, 653))

        pg.display.update()
        clock.tick(60)


def coords_entry_screen():
    global menuSelect, current_user, active_list, current_latitude, current_longitude

    connect_database()

    active_list = {
        "start_lat_active": False,
        "start_long_active": False,
    }

    start_lat_text = ""
    start_long_text = ""
    enterdata = False
    error1 = 0
    error2 = 0
    datain = 0
    c_entry = True

    while c_entry:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()

            if event.type == pg.KEYDOWN:
                active_list["start_lat_active"], start_lat_text = handle_text_input(
                    event, active_list["start_lat_active"], start_lat_text, 12
                )
                active_list["start_long_active"], start_long_text = handle_text_input(
                    event, active_list["start_long_active"], start_long_text, 12
                )

                if all_inactive():
                    if event.key == pg.K_b:
                        close_database()
                        c_entry = False
                        menuSelect = 3
                    elif event.key == pg.K_q:
                        close_database()
                        pg.quit()
                        quit()

            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pg.mouse.get_pos()

                    if s_lat_box.collidepoint(pos):
                        make_active("start_lat_active")
                    elif s_long_box.collidepoint(pos):
                        make_active("start_long_active")
                    else:
                        make_active(None)

                    if backrect.collidepoint(pos):
                        c_entry = False
                        menuSelect = 3

                    if enter_rect.collidepoint(pos):
                        if is_float(start_lat_text) and is_float(start_long_text):
                            if -90 <= float(start_lat_text) <= 90 and -180 <= float(start_long_text) <= 180:
                                enterdata = True
                            else:
                                error2 = True
                        else:
                            error1 = True

        screen.blit(backgroundimg, (0, 0))

        s_lat_color = LIME if active_list["start_lat_active"] else BLACK
        s_long_color = LIME if active_list["start_long_active"] else BLACK

        draw_button(screen, pg.Rect(150, 250, 760, 100), WHITE, GREY, 3)
        s_lat_box = data_input(
            "Latitude", 150, 250, 760, 100,
            s_lat_color, start_lat_text,
            active_list["start_lat_active"], 16, option_font
        )

        draw_button(screen, pg.Rect(150, 390, 760, 100), WHITE, GREY, 3)
        s_long_box = data_input(
            "Longitude", 150, 390, 760, 100,
            s_long_color, start_long_text,
            active_list["start_long_active"], 16, option_font
        )

        screen.blit(enterlocationimg, [130, 80])

        backrect = pg.Rect(10, 20, 185, 60)
        draw_button(screen, backrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, backrect, 4, 2)
        back_text = efont.render("BACK", True, BLACK)
        screen.blit(back_text, (45, 27))

        enter_rect = pg.Rect(450, 605, 200, 80)
        draw_button(screen, enter_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, enter_rect, 4)
        enter_text = efont.render("ENTER", True, BLACK)
        screen.blit(enter_text, (481, 623))

        if error1 == 1:
            screen.blit(nonnumber_error, (245, 215))
            error1_close = pg.Rect(777, 215, 40, 40)
            if error1_close.collidepoint(pos):
                error1 = 2
        elif error1 == 2:
            del error1_close
            error1 = 0

        if error2 == 1:
            screen.blit(boundserror, (245, 215))
            error2_close = pg.Rect(777, 215, 40, 40)
            if error2_close.collidepoint(pos):
                error2 = 2
        elif error2 == 2:
            del error2_close
            error2 = 0

        if datain == 1:
            screen.blit(datainimg, (245, 215))
            datain_close = pg.Rect(777, 215, 40, 40)
            if datain_close.collidepoint(pos):
                datain = 2
        elif datain == 2:
            del datain_close
            datain = 0

        notetext = sign_font.render(
            "Note: Latitude between -90 to 90, Longitude between -180 and 180.",
            True, BLACK
        )
        screen.blit(notetext, (50, 540))

        if enterdata and start_lat_text != "" and start_long_text != "":
            current_latitude = float(start_lat_text)
            current_longitude = float(start_long_text)
            datain = 1
            enterdata = False
            start_lat_text = ""
            start_long_text = ""

        pg.display.update()
        clock.tick(60)
def weatherdata_screen():
    global menuSelect, current_user, c_userID, current_latitude, current_longitude
    connect_database()
    datapopup = True
    dayswitch = 1

    with urlopen(f"https://api.openweathermap.org/data/2.5/forecast?lat={current_latitude}&lon={current_longitude}&appid=85a196e1b266d5c4e6c13d9f0969f85e") as response:
        source = response.read()  # retrieves json data with api request
        weatherdata1 = json.loads(source)

    city_name = weatherdata1.get("city", {}).get("name")
    country = weatherdata1.get("city", {}).get("country")
    if city_name and country:
        region = f"{city_name}, {country}"
    else:
        region = "Unavailable"

    truncated_weatherdata = weatherdata1["list"][:16]  # first 16 x 3 hours = 48 hours
    day1truncated_weatherdata = truncated_weatherdata[:8]
    day2truncated_weatherdata = truncated_weatherdata[8:]

    day1temperaturelist = []
    day1visibilitylist = []
    day1windspeedlist = []
    day1windgustlist = []

    for entry in day1truncated_weatherdata:
        day1temp_c = round(entry["main"]["temp"] - 273.15, 2)
        day1temperaturelist.append(day1temp_c)

        day1vis = round(entry.get("visibility", 0), 2)
        day1visibilitylist.append(day1vis)

        day1wind_speed = round(entry["wind"]["speed"] * 3.6, 2)
        day1windspeedlist.append(day1wind_speed)

        day1wind_gust = round(entry["wind"].get("gust", 0) * 3.6, 2)
        day1windgustlist.append(day1wind_gust)

    day1min_temp = round(min(day1temperaturelist), 1)
    day1max_temp = round(max(day1temperaturelist), 1)
    day1avg_temp = round(sum(day1temperaturelist) / len(day1temperaturelist), 1)
    day1max_gust = max(day1windgustlist)
    day1max_gust_index = day1windgustlist.index(day1max_gust)
    day1gust_direction = day1truncated_weatherdata[day1max_gust_index]["wind"].get("deg", 0)
    day1max_speed = max(day1windspeedlist)
    day1max_speed_index = day1windspeedlist.index(day1max_speed)
    day1speed_direction = day1truncated_weatherdata[day1max_speed_index]["wind"].get("deg", 0)
    day1mode_visibility = statistics.mode(day1visibilitylist)

    day2temperaturelist = []
    day2visibilitylist = []
    day2windspeedlist = []
    day2windgustlist = []

    for entry in day2truncated_weatherdata:
        day2temp_c = round(entry["main"]["temp"] - 273.15, 2)
        day2temperaturelist.append(day2temp_c)

        day2vis = round(entry.get("visibility", 0), 2)
        day2visibilitylist.append(day2vis)

        day2wind_speed = round(entry["wind"]["speed"] * 3.6, 2)
        day2windspeedlist.append(day2wind_speed)

        day2wind_gust = round(entry["wind"].get("gust", 0) * 3.6, 2)
        day2windgustlist.append(day2wind_gust)

    day2min_temp = round(min(day2temperaturelist), 1)
    day2max_temp = round(max(day2temperaturelist), 1)
    day2avg_temp = round(sum(day2temperaturelist) / len(day2temperaturelist), 1)
    day2max_gust = max(day2windgustlist)
    day2max_gust_index = day2windgustlist.index(day2max_gust)
    day2gust_direction = day2truncated_weatherdata[day2max_gust_index]["wind"].get("deg", 0)
    day2max_speed = max(day2windspeedlist)
    day2max_speed_index = day2windspeedlist.index(day2max_speed)
    day2speed_direction = day2truncated_weatherdata[day2max_speed_index]["wind"].get("deg", 0)
    day2mode_visibility = statistics.mode(day2visibilitylist)

    safety = ""
    safety2 = ""

    firstentryday1 = day1truncated_weatherdata[0]
    original_datetime_str = firstentryday1["dt_txt"]
    dt_object = datetime.strptime(original_datetime_str, "%Y-%m-%d %H:%M:%S")
    day1 = dt_object.strftime("%d/%m/%Y")
    next_day = dt_object + timedelta(days=1)
    day2 = next_day.strftime("%d/%m/%Y")

    confirmdatasave = False
    displaydatamsg = 0
    day1colour = GREY
    day2colour = WHITE
    stats = True

    while stats:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_q:
                    pg.quit()
                    quit()
                if event.key == pg.K_b:
                    stats = False
                    menuSelect = 3
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pg.mouse.get_pos()
                    if backrect.collidepoint(pos):
                        print(region)
                        stats = False
                        menuSelect = 3
                    if day1rect.collidepoint(pos):
                        dayswitch = 1
                        day1colour = GREY
                        day2colour = WHITE
                    if day2rect.collidepoint(pos):
                        dayswitch = 2
                        day1colour = WHITE
                        day2colour = GREY
                    if save_rect.collidepoint(pos):
                        confirmdatasave = True

        # Drawing screen
        screen.blit(backgroundimg, (0, 0))
        screen.blit(weatherdataimg, (160, 80))

        backrect = pg.Rect(10, 20, 185, 60)
        draw_button(screen, backrect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, backrect, 4, 2)
        back_text = efont.render("BACK", True, BLACK)
        screen.blit(back_text, (45, 27))

        day1rect = pg.Rect(295, 185, 215, 60)
        draw_button(screen, day1rect, day1colour, GREY, 2)
        pg.draw.rect(screen, BLACK, day1rect, 4, 2)
        day1_text = efont.render(f"{day1}", True, BLACK)
        screen.blit(day1_text, (303, 192))

        day2rect = pg.Rect(580, 185, 215, 60)
        draw_button(screen, day2rect, day2colour, GREY, 2)
        pg.draw.rect(screen, BLACK, day2rect, 4, 2)
        day2_text = efont.render(f"{day2}", True, BLACK)
        screen.blit(day2_text, (588, 192))

        bigbox = pg.Rect(85, 260, 900, 320)
        pg.draw.rect(screen, WHITE, bigbox)
        pg.draw.rect(screen, BLACK, bigbox, 4, 2)

        save_rect = pg.Rect(450, 605, 200, 80)
        draw_button(screen, save_rect, WHITE, GREY, 2)
        pg.draw.rect(screen, BLACK, save_rect, 4)
        enter_text = efont.render("SAVE", True, BLACK)
        screen.blit(enter_text, (492, 623))

        latlongtext = sign_font.render(f"Latitude: {current_latitude} | Longitude: {current_longitude} | Region: {region}", True, BLACK)
        screen.blit(latlongtext, (100, 280))

        # Weather text
        if dayswitch == 1:
            text1 = sign_font.render(f"Temperature | Max: {day1max_temp}°C | Min: {day1min_temp}°C | Average: {day1avg_temp}°C", True, BLACK)
            text2 = sign_font.render(f"Visibility: You should be able to clearly see ~{day1mode_visibility}m out.", True, BLACK)
            text3 = sign_font.render(f"Wind | Max Speed: {day1max_speed}km/h | Direction of Max Speed: {day1speed_direction}°T", True, BLACK)
            text4 = sign_font.render(f"Wind | Max Gust: {day1max_gust}km/h | Direction of Max Gust: {day1gust_direction}°T", True, BLACK)
            if day1max_speed >= 20 or day1max_gust >= 20:
                text5 = sign_font.render(f"Safety Summary: Unsafe as winds/gusts above 20 km/h.", True, BLACK)
                safety = "Unsafe"
                screen.blit(unsafeicon, (905, 520))
            else:
                text5 = sign_font.render(f"Safety Summary: Safe as winds/gusts below 20 km/h.", True, BLACK)
                safety = "Safe"
                screen.blit(safeicon, (905, 520))
        elif dayswitch == 2:
            text1 = sign_font.render(f"Temperature | Max: {day2max_temp}°C | Min: {day2min_temp}°C | Average: {day2avg_temp}°C", True, BLACK)
            text2 = sign_font.render(f"Visibility: You should be able to clearly see ~{day2mode_visibility}m out.", True, BLACK)
            text3 = sign_font.render(f"Wind | Max Speed: {day2max_speed}km/h | Direction of Max Speed: {day2speed_direction}°T", True, BLACK)
            text4 = sign_font.render(f"Wind | Max Gust: {day2max_gust}km/h | Direction of Max Gust: {day2gust_direction}°T", True, BLACK)
            if day2max_speed >= 20 or day2max_gust >= 20:
                text5 = sign_font.render(f"Safety Summary: Unsafe as winds/gusts above 20 km/h.", True, BLACK)
                safety2 = "Unsafe"
                screen.blit(unsafeicon, (905, 520))
            else:
                text5 = sign_font.render(f"Safety Summary: Safe as winds/gusts below 20 km/h.", True, BLACK)
                safety2 = "Safe"
                screen.blit(safeicon, (905, 520))

        screen.blit(text1, (100, 330))
        screen.blit(text2, (100, 380))
        screen.blit(text3, (100, 430))
        screen.blit(text4, (100, 480))
        screen.blit(text5, (100, 530))

        pg.display.update()
        clock.tick(60)

# Main game loop
gameMenu()
while True:
    if menuSelect == 0:
        gameMenu()
    elif menuSelect == 1:
        log_in_menu()
    elif menuSelect == 2:
        sign_up_menu()
    elif menuSelect == 3:
        home_screen()
    elif menuSelect == 4:
        coords_entry_screen()
    elif menuSelect == 5:
        weatherdata_screen()
