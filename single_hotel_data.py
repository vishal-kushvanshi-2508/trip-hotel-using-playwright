
#====================without safe_text(), ================


import asyncio
from playwright.async_api import async_playwright
import json
import time
import os
from store_data_database import *


async def room_detail(page, room):

    # ===================================
    # FAST ROOM DETAIL
    # ===================================

    # room name
    room_name = await room.locator(
        "xpath=.//span[contains(@class,'commonRoomCard-title')]"
    ).text_content(timeout=2000)

    room_name = room_name.strip() if room_name else ""

    # bed type
    bed_type_locator = room.locator(
        "xpath=.//span[contains(@class,'baseRoom-bedsInfo_title')]"
    )

    bed_type = ""

    if await bed_type_locator.is_visible():

        bed_type = await bed_type_locator.first.text_content(timeout=2000)

        bed_type = bed_type.strip() if bed_type else ""

    # ===================================
    # FACILITIES FAST
    # ===================================

    facilities = await room.locator(
        "xpath=.//div[contains(@class,'baseRoom-facility')]//span[contains(@class,'baseRoom-facility_title')]"
    ).all_text_contents()

    facilities = [
        x.strip()
        for x in facilities
        if x.strip()
    ]

    # ===================================
    # IMAGE URLS FAST
    # ===================================

    image_urls = await room.locator(
        "xpath=.//div[contains(@class,'slideItem')]//img"
    ).evaluate_all("""
        elements => elements.map(
            e => e.getAttribute('src')
        )
    """)

    image_urls = list(set([
        x for x in image_urls
        if x
    ]))

    # ===================================
    # OPEN POPUP
    # ===================================

    amenities_button = room.locator(
        "xpath=.//div[@data-test-id='baseRoom-roomAmenities']"
    )

    if await amenities_button.is_visible():

        await amenities_button.click()

        await page.wait_for_selector(
            "xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]",
            timeout=10000
        )

    # ===================================
    # EXTRA FACILITIES
    # ===================================

    detail_sections = {}

    section_locator = page.locator(
        "xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]//li[contains(@class,'baseRoomLayer-facilityItem__VOVJx')]"
    )

    section_count = await section_locator.count()

    for k in range(section_count):

        section = section_locator.nth(k)

        title = await section.locator(
            "xpath=.//p[contains(@class,'baseRoomLayer-facilityItem_title__')]"
        ).text_content(timeout=2000)

        title = title.strip() if title else ""

        items = await section.locator(
            "xpath=.//span[contains(@class,'baseRoomLayer-subItem_content__')]"
        ).all_text_contents()

        items = [
            x.strip()
            for x in items
            if x.strip()
        ]

        detail_sections[title] = items

    # ===================================
    # CHILD POLICIES FAST
    # ===================================

    child_policies = await page.locator(
        "xpath=//div[contains(@class,'baseRoomLayer-childPolicy__')]//span[contains(@class,'baseRoomLayer-childPolicy_desc__')]"
    ).all_text_contents()

    child_policies = [
        x.strip()
        for x in child_policies
        if x.strip()
    ]

    detail_sections["Child Policies"] = child_policies

    # ===================================
    # EXTRA BED
    # ===================================

    extra_bed_locator = page.locator(
        "xpath=//div[contains(@class,'extraBedPolicy-desc__')]"
    )

    extra_bed = ""

    if await extra_bed_locator.is_visible():

        extra_bed = await extra_bed_locator.text_content(timeout=2000)

        extra_bed = extra_bed.strip() if extra_bed else ""

    detail_sections["Cots and Extra Beds"] = extra_bed

    # ===================================
    # CLOSE POPUP
    # ===================================

    await page.evaluate("""
    () => {
        const btn = document.querySelector(
            "i[class*='galleryModal-close']"
        );
        if(btn) btn.click();
    }
    """)

    # close_button = page.locator(
    #     'xpath=//i[contains(@class,"galleryModal-close")]'
    # )

    

    # if await close_button.is_visible():

    #     await close_button.click(force=True)

    # ===================================
    # FINAL DATA
    # ===================================

    room_fetures_detail = {
        "room_name": room_name,
        "bed_type": bed_type,
        "facilities": facilities,
        "extra_facilities": detail_sections,
        "image_urls": image_urls
    }

    return room_fetures_detail


async def price_detail(room):

    # ===================================
    # OPEN MORE PRICE
    # ===================================

    more_price_locator = room.locator(
        'xpath=.//span[@class="foldButton-fold_text__xsBlX"]'
    )

    if await more_price_locator.is_visible():

        await more_price_locator.click()

    # ===================================
    # WAIT PRICE SECTION
    # ===================================

    await room.locator(
        'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
    ).first.wait_for(timeout=3000)

    room_choose = room.locator(
        'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
    )

    room_choose_count = await room_choose.count()

    first_rooms = []

    for i in range(room_choose_count):

        room_item = room_choose.nth(i)

        # ===================================
        # CHOICES FAST
        # ===================================

        choices = await room_item.locator(
            'xpath=.//div[contains(@class,"basicSaleRoomItemBox__wFLMD")]//div'
        ).all_text_contents()

        choices = list(set([
            x.strip()
            for x in choices
            if x.strip()
        ]))

        # premium
        premium_locator = room_item.locator(
            'xpath=.//div[contains(@class,"premiumInfo")]'
        )

        if await premium_locator.is_visible():

            premium = await premium_locator.first.text_content(timeout=2000)

            premium = premium.strip() if premium else ""

            if premium:
                choices.insert(0, premium)

        # adults
        adults = await room_item.locator(
            'xpath=.//i[contains(@class,"ic_adult")]'
        ).count()

        sleeps = f"{adults} Adults"

        # ===================================
        # SMALL FUNCTION
        # ===================================

        async def get_text(locator):

            if await locator.is_visible():

                txt = await locator.first.text_content(timeout=2000)

                return txt.strip() if txt else ""

            return ""

        promotion = await get_text(
            room_item.locator(
                'xpath=(.//div[contains(@class,"promotionTag")])[1]//span'
            )
        )

        discount = await get_text(
            room_item.locator(
                'xpath=(.//div[contains(@class,"discountTag")])[1]//span'
            )
        )

        original_price = await get_text(
            room_item.locator(
                'xpath=.//div[contains(@class,"deletePrice")]'
            )
        )

        current_price = await get_text(
            room_item.locator(
                'xpath=.//div[contains(@class,"displayPrice")]'
            )
        )

        total_price = await get_text(
            room_item.locator(
                'xpath=.//div[contains(@class,"priceExplain")]'
            )
        )

        availability = await get_text(
            room_item.locator(
                'xpath=.//div[contains(@class,"inspire")]'
            )
        )

        room_token = await room_item.get_attribute(
            "data-saleroom-key"
        ) or ""

        result = {
            "Your Choices": choices,
            "Sleeps": sleeps,
            "Today's Price": {
                "Promotion": promotion,
                "Discount": discount,
                "Original Price": original_price,
                "Current Price": current_price,
                "Total Price": total_price,
                "Availability": availability,
                "Room Token": room_token
            }
        }

        first_rooms.append(result)

    return first_rooms


async def trip_hotel_data():

    trip_start_time = time.time()

    print("------ FAST SCRAPE STARTED ------")

    save_folder = r"D:\vishal_kushvanshi\play_wright_pages\trip_single_hotel"

    os.makedirs(save_folder, exist_ok=True)

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            channel="chrome",
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--no-sandbox"
            ]
        )

        context = await browser.new_context(
            viewport={"width": 1366, "height": 768}
        )

        page = await context.new_page()

        # ===================================
        # BLOCK HEAVY FILES
        # ===================================

        await page.route(
            "**/*",
            lambda route: (
                route.abort()
                if route.request.resource_type in [
                    # "image",
                    "media",
                    # "font"
                    # "stylesheet"
                ]
                else route.continue_()
            )
        )

        # ===================================
        # URL
        # ===================================

        url = "https://in.trip.com/hotels/guangzhou-hotel-detail-106339867/country-inn-suites-by-radisson-hotel/?checkin=2026-05-15&city=32&module=list&link=button&from_page=list&adult=1&checkout=2026-05-16"

        await page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=3000
        )

        # hotel name
        hotel_location = await page.locator(
            "xpath=//h1"
        ).text_content(timeout=2000)

        hotel_location = hotel_location.strip()

        # wait room cards
        await page.wait_for_selector(
            "xpath=//div[contains(@class,'commonRoomCard__BpNjl')]",
            timeout=3000
        )

        # expand all rooms
        expand_button = page.locator(
            'xpath=//div//span[@class="mainRoomList-foldButton_text__yb3An"]'
        )

        if await expand_button.is_visible():

            await expand_button.click()

        # room cards
        room_cards = page.locator(
            "xpath=//div[contains(@class,'commonRoomCard__BpNjl')]"
        )

        room_count = await room_cards.count()

        print("hotel room count :", room_count)

        all_rooms = []

        # ===================================
        # SCRAPE ROOMS
        # ===================================

        for i in range(room_count):

            print(f"scraping room {i+1}")

            room = room_cards.nth(i)

            room_fetures_detail = await room_detail(
                page,
                room
            )

            price_details = await price_detail(room)

            room_data = {
                "hotel_location": hotel_location,
                "hotel_url": url,
                **room_fetures_detail,
                "price_detail": price_details
            }

            all_rooms.append(room_data)

        # ===================================
        # SAVE JSON
        # ===================================

        save_folder = r"D:\vishal_kushvanshi\play_wright_pages\trip_single_hotel"

        os.makedirs(save_folder, exist_ok=True)

        screenshot_index = 1
        # screenshot
        print("------ tack screenshot : ------")

        full_screen_locator = page.locator(
            'xpath=//div[@id="hp_container"]'
        )

        room_screen = os.path.join(
            save_folder,
            f"true_headless_using_async_method_scroll_screen_{screenshot_index}.png"
        )

        await full_screen_locator.screenshot(
            path=room_screen
        )

        with open(
            "fast_trip_async_data.json",
            "w",
            encoding="utf-8"
        ) as jsonf:

            json.dump(
                all_rooms,
                jsonf,
                indent=4,
                ensure_ascii=False
            )

        # ===================================
        # OPTIONAL DATABASE
        # ===================================

        insert_single_hotel_detail_table(
            list_data=all_rooms
        )

        await browser.close()

    print(
        "TOTAL TIME :",
        time.time() - trip_start_time
    )














# from playwright.sync_api import sync_playwright
# import json
# import time
# import os
# from store_data_database import *
# # from main import *

# #=============================================
# #-------------------- sync only one screenshot capture--------------------------------------
# #=============================================

# def room_detail(page, room):
#     #===================================
#     # #--------name and facilities -----------
#     #===================================
    
#     print("------facilities -----------")


#     # room name
#     room_name = room.locator(
#         "xpath=.//span[contains(@class,'commonRoomCard-title')]"
#     ).inner_text().strip()


#     # bed type
#     bed_type = ""
#     bed_locator = room.locator(
#         "xpath=.//span[contains(@class,'baseRoom-bedsInfo_title')]"
#     )
#     if bed_locator.count() > 0:
#         bed_type = bed_locator.first.inner_text().strip()


#     # facilities
#     facilities = []
#     facility_locator = room.locator(
#         "xpath=.//div[contains(@class,'baseRoom-facility')]//span[contains(@class,'baseRoom-facility_title')]"
#     )
    
#     facility_count = facility_locator.count() 
#     for j in range(facility_count):
#         text = facility_locator.nth(j).inner_text().strip()
#         facilities.append(text)


#     # image
#     img_locator = room.locator(
#         "xpath=.//div[contains(@class,'slideItem')]//img"
#     )

#     image_count = img_locator.count()
#     image_urls = []
#     for j in range(image_count):
#         src = img_locator.nth(j).get_attribute("src")

#         if src and src not in image_urls:
#             image_urls.append(src)


#     # click on read more text.
#     room.locator("//div[@data-test-id='baseRoom-roomAmenities']").click()


#     # open read more page after that tack screenshot .
#     page.wait_for_selector("xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]//li[contains(@class,'baseRoomLayer-facilityItem__VOVJx')]")

#     # extra facilities
#     detail_sections = {}

#     section_locator = page.locator(
#         "xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]//li[contains(@class,'baseRoomLayer-facilityItem__VOVJx')]"
#     )

#     section_count = section_locator.count()

#     for k in range(section_count):

#         section = section_locator.nth(k)

#         # section title
#         title = section.locator(
#             "xpath=.//p[contains(@class,'baseRoomLayer-facilityItem_title__')]"
#         ).inner_text().strip()

#         # section items
#         item_locator = section.locator(
#             "xpath=.//span[contains(@class,'baseRoomLayer-subItem_content__')]"
#         )

#         item_count = item_locator.count()

#         items = []
#         for j in range(item_count):

#             item_text = item_locator.nth(j).inner_text().strip()

#             if item_text:
#                 items.append(item_text)

#         detail_sections[title] = items


#     # CHILD POLICIES
#     child_policy_locator = page.locator(
#         "xpath=//div[contains(@class,'baseRoomLayer-childPolicy__')]//span[contains(@class,'baseRoomLayer-childPolicy_desc__')]"
#     )

#     child_policy_count = child_policy_locator.count()

#     child_policies = []

#     for i in range(child_policy_count):

#         text = child_policy_locator.nth(i).inner_text().strip()

#         if text:
#             child_policies.append(text)
#     detail_sections["Child Policies"] = child_policies


#     # COTS AND EXTRA BEDS
#     extra_bed = page.locator(
#         "xpath=//div[contains(@class,'extraBedPolicy-desc__')]"
#     ).inner_text().strip()

#     detail_sections["Cots and Extra Beds"] = extra_bed


#     # room details structure
#     room_fetures_detail = {
#         "room_name": room_name,
#         "bed_type": bed_type,
#         "facilities": facilities,
#         "extra_facilities": detail_sections,
#         "image_urls": image_urls
#     }


#     # Wait until close icon is visible
#     close_button = page.locator(
#         '//i[contains(@class,"galleryModal-close")]'
#     )

#     close_button.wait_for(state="visible", timeout=10000)

#     # Click the close button
#     close_button.click(force=True)

#     return room_fetures_detail 


# def price_detail(room):
#     print("---------price_detail-----------")

#     more_price_locator = room.locator('//span[@class="foldButton-fold_text__xsBlX"]') 
#     if more_price_locator.count() > 0 :
#         more_price_locator.click()


#     # wait inside current room
#     room.locator(
#         'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
#     ).first.wait_for(timeout=60000)   

#     room_choose = room.locator(
#         'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
#     )

#     room_choose_count = room_choose.count()
#     first_rooms = []
#     for i in range(room_choose_count):

#         room = room_choose.nth(i)

#         # YOUR CHOICES
#         choices = []
#         choice_elements = room.locator(
#             'xpath=.//div[contains(@class,"basicSaleRoomItemBox__wFLMD")]//div'
#         )

#         choice_elements_count = choice_elements.count()
#         for j in range(choice_elements_count):

#             txt = choice_elements.nth(j).inner_text().strip()

#             if txt and txt not in choices:
#                 choices.append(txt)
        

#         # premium info
#         premium_locator = room.locator(
#             'xpath=.//div[contains(@class,"premiumInfo")]'
#         )
#         if premium_locator.count() > 0:
#             premium = premium_locator.first.inner_text().strip()
#             choices.insert(0, premium)


#         # SLEEPS
#         adults = room.locator(
#             'xpath=.//i[contains(@class,"ic_adult")]'
#         ).count()

#         sleeps = f"{adults} Adults"


#         # promotion
#         promotion_locator = room.locator(
#             'xpath=(.//div[contains(@class,"promotionTag")])[1]//span'
#         )

#         if promotion_locator.count() > 0:
#             promotion = promotion_locator.first.inner_text().strip()
#         else:
#             promotion = ""


#         # discount
#         discount_locator = room.locator(
#             'xpath=(.//div[contains(@class,"discountTag")])[1]//span'
#         )

#         if discount_locator.count() > 0:
#             discount = discount_locator.first.inner_text().strip()
#         else:
#             discount = ""
            

#         # original price
#         original_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"deletePrice")]'
#         )

#         if original_price_locator.count() > 0:
#             original_price = original_price_locator.first.inner_text().strip()
#         else:
#             original_price = ""


#         # current price
#         current_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"displayPrice")]'
#         )

#         if current_price_locator.count() > 0:
#             current_price = current_price_locator.first.inner_text().strip()
#         else:
#             current_price = ""


#         # total price
#         total_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"priceExplain")]'
#         )

#         if total_price_locator.count() > 0:
#             total_price = total_price_locator.first.inner_text().strip()
#         else:
#             total_price = ""


#         # availability
#         availability_locator = room.locator(
#             'xpath=.//div[contains(@class,"inspire")]'
#         )

#         if availability_locator.count() > 0:
#             availability = availability_locator.first.inner_text().strip()
#         else:
#             availability = ""

#         # room_token

#         room_token = room.get_attribute("data-saleroom-key") or ""

#         # ====================================
#         # FINAL RESULT
#         # ====================================

#         result = {
#             "Your Choices": choices,
#             "Sleeps": sleeps,
#             "Today's Price": {
#                 "Promotion": promotion,
#                 "Discount": discount,
#                 "Original Price": original_price,
#                 "Current Price": current_price,
#                 "Total Price": total_price,
#                 "Availability": availability,
#                 "Room Token": room_token
#             }
#         }

#         first_rooms.append(result)

#     return first_rooms 


# def trip_hotel_data():

#     trip_start_time = time.time()
    
#     print("------scrape_rooms------------")


#     # save_folder = r"D:\vishal_kushvanshi\play_wright_pages\trip_single_hotel\hotel_screenshort"
#     save_folder = r"D:\vishal_kushvanshi\play_wright_pages\trip_single_hotel"
#     os.makedirs(save_folder, exist_ok=True)

#     # save_folder = os.path.join(folder_path, "screenshots")
#     # # create screenshot folder
#     # os.makedirs(save_folder, exist_ok=True)


#     with sync_playwright() as p:

#         browser = p.chromium.launch(
#             channel="chrome",   # IMPORTANT
#             headless=False,
#             args=[
#                 "--disable-blink-features=AutomationControlled" # Used to pass Chrome startup arguments.
#             ]
#         )

#         context = browser.new_context(
#             viewport={"width": 1366, "height": 768},
#             user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",

#             # OPTIONAL
#             geolocation={"latitude": 28.6139, "longitude": 77.2090},
#             permissions=["geolocation"]   # AUTO ALLOW
#         )

#         page = context.new_page()

#         # page.add_init_script("""
#         #     Object.defineProperty(navigator, 'webdriver', {
#         #         get: () => undefined
#         #     })
#         # """)

#         # # country by suite by radisson 
#         url = "https://in.trip.com/hotels/guangzhou-hotel-detail-106339867/country-inn-suites-by-radisson-hotel/?checkin=2026-05-15&city=32&module=list&link=button&from_page=list&adult=1&checkout=2026-05-16"


#         ## url of new delhi 
#         # url = "https://in.trip.com/hotels/new-delhi-hotel-detail-2903893/roseate-house-new-delhi/?checkin=2026-05-15&city=495&module=list&link=button&from_page=list&adult=1&checkout=2026-05-16"

#         page.goto(url, wait_until="load", timeout=60000)

#         screenshot_index = 1

#         all_rooms = []

#         # hotel_location 
#         hotel_location = page.locator("h1").inner_text()

#         # all room cards 
#         page.wait_for_selector("xpath=//div[contains(@class,'commonRoomCard__BpNjl')]")

#         page.locator('//div//span[@class="mainRoomList-foldButton_text__yb3An"]').click()

#         # room cards
#         room_cards = page.locator(
#             "xpath=//div[contains(@class,'commonRoomCard__BpNjl')]"
#         )
        
#         room_count = room_cards.count()

#         print("hotel conut ; ", room_count)
#         for i in range(room_count):
#             room = room_cards.nth(i)

#             # ==================================
#             # #--------room name and facilities -----------
#             # ==================================

#             room_fetures_detail = room_detail(page, room)

#             room_data = {
#                 "hotel_location": hotel_location,
#                 "hotel_url": url,
#                 **room_fetures_detail
#             }


#             # ==================================
#             # #--------price detail -----------
#             # ==================================

#             first_rooms  = price_detail(room)
            
#             room_data["price_detail"] = first_rooms


#             all_rooms.append(room_data)
#             # break

#         print("1 trip time difference  : ", time.time() - trip_start_time)
        

#         # ROOM SCREENSHOT
#         print("------ tack screenshot : ------")

#         full_screen_locator = page.locator('//div[@id="hp_container"]')
#         room_screen = os.path.join(
#             save_folder,
#             f"scroll_screen_{screenshot_index}.png"
#         )
#         full_screen_locator.screenshot(path=room_screen)

        

#         with open("single_suites1.json", "w", encoding='utf-8') as jsonf:
#             json.dump(all_rooms, jsonf, indent=4)

#         # # insert data 
#         insert_single_hotel_detail_table(list_data = all_rooms)

#         # time.sleep(4)

#         browser.close()
    
#     print("2 trip time difference  : ", time.time() - trip_start_time)
    














# #=============================================
# #--------------------sync method capture all visible page --------------------------------------
# #=============================================



# from playwright.sync_api import sync_playwright
# import json
# import time
# import os
# from store_data_database import *



# def room_detail(page, room, save_folder, screenshot_index):
#     #===================================
#     # #--------name and facilities -----------
#     #===================================
    
#     print("------facilities -----------")


#     # room name
#     room_name = room.locator(
#         "xpath=.//span[contains(@class,'commonRoomCard-title')]"
#     ).inner_text().strip()


#     # bed type
#     bed_type = ""
#     bed_locator = room.locator(
#         "xpath=.//span[contains(@class,'baseRoom-bedsInfo_title')]"
#     )
#     if bed_locator.count() > 0:
#         bed_type = bed_locator.first.inner_text().strip()


#     # facilities
#     facilities = []
#     facility_locator = room.locator(
#         "xpath=.//div[contains(@class,'baseRoom-facility')]//span[contains(@class,'baseRoom-facility_title')]"
#     )

#     for j in range(facility_locator.count()):
#         text = facility_locator.nth(j).inner_text().strip()
#         facilities.append(text)


#     # image
#     img_locator = room.locator(
#         "xpath=.//div[contains(@class,'slideItem')]//img"
#     )

#     image_urls = []
#     for j in range(img_locator.count()):
#         src = img_locator.nth(j).get_attribute("src")

#         if src and src not in image_urls:
#             image_urls.append(src)


#     # click on read more text.
#     room.locator("[data-test-id='baseRoom-roomAmenities']").click()


#     # open read more page after that tack screenshot .
#     page.wait_for_selector("xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]//li[contains(@class,'baseRoomLayer-facilityItem__VOVJx')]")
#     # page.wait_for_selector('xpath=//div[@class="roomGallery-main__GokXE"]')
#     page.wait_for_timeout(700)

#     screenshot_index += 1
#     modal_screen = os.path.join(
#         save_folder,
#         f"scroll_screen_{screenshot_index}.png"
#     )

#     room.screenshot(path=modal_screen)


#     # extra facilities
#     detail_sections = {}

#     section_locator = page.locator(
#         "xpath=//ul[contains(@class,'baseRoomLayer-facilitys__')]//li[contains(@class,'baseRoomLayer-facilityItem__VOVJx')]"
#     )

#     section_count = section_locator.count()

#     for k in range(section_count):

#         section = section_locator.nth(k)

#         # section title
#         title = section.locator(
#             "xpath=.//p[contains(@class,'baseRoomLayer-facilityItem_title__')]"
#         ).inner_text().strip()

#         # section items
#         item_locator = section.locator(
#             "xpath=.//span[contains(@class,'baseRoomLayer-subItem_content__')]"
#         )

#         item_count = item_locator.count()

#         items = []
#         for j in range(item_count):

#             item_text = item_locator.nth(j).inner_text().strip()

#             if item_text:
#                 items.append(item_text)

#         detail_sections[title] = items


#     # CHILD POLICIES
#     child_policy_locator = page.locator(
#         "xpath=//div[contains(@class,'baseRoomLayer-childPolicy__')]//span[contains(@class,'baseRoomLayer-childPolicy_desc__')]"
#     )

#     child_policy_count = child_policy_locator.count()

#     child_policies = []

#     for i in range(child_policy_count):

#         text = child_policy_locator.nth(i).inner_text().strip()

#         if text:
#             child_policies.append(text)
#     detail_sections["Child Policies"] = child_policies


#     # COTS AND EXTRA BEDS
#     extra_bed = page.locator(
#         "xpath=//div[contains(@class,'extraBedPolicy-desc__')]"
#     ).inner_text().strip()

#     detail_sections["Cots and Extra Beds"] = extra_bed


#     # room details structure
#     room_fetures_detail = {
#         "room_name": room_name,
#         "bed_type": bed_type,
#         "facilities": facilities,
#         "extra_facilities": detail_sections,
#         "image_urls": image_urls
#     }


#     # Wait until close icon is visible
#     close_button = page.locator(
#         '//i[contains(@class,"galleryModal-close")]'
#     )

#     close_button.wait_for(state="visible", timeout=10000)

#     # Click the close button
#     close_button.click(force=True)

#     return room_fetures_detail , screenshot_index



# def price_detail(room, save_folder, screenshot_index):
#     print("---------price_detail-----------")

#     more_price_status = False
#     more_price_locator = room.locator('//span[@class="foldButton-fold_text__xsBlX"]') 
#     if more_price_locator.count() > 0 :
#         more_price_locator.click()
#         more_price_status = True


#     # wait inside current room
#     room.locator(
#         'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
#     ).first.wait_for(timeout=60000)   

#     room_choose = room.locator(
#         'xpath=.//div[contains(@class,"saleRoomItemBox__orNIv")]'
#     )

#     choose_count = room_choose.count()

#     # print("choose count :", choose_count)

#     if more_price_status:
#         screenshot_index += 1

#         # ROOM SCREENSHOT
#         room_screen = os.path.join(
#             save_folder,
#             f"scroll_screen_{screenshot_index}.png"
#         )
#         room.screenshot(path=room_screen)

#     first_rooms = []

#     for i in range(room_choose.count()):

#         room = room_choose.nth(i)

#         # YOUR CHOICES
#         choices = []
#         choice_elements = room.locator(
#             'xpath=.//div[contains(@class,"basicSaleRoomItemBox__wFLMD")]//div'
#         )

#         for j in range(choice_elements.count()):

#             txt = choice_elements.nth(j).inner_text().strip()

#             if txt and txt not in choices:
#                 choices.append(txt)
        

#         # premium info
#         premium_locator = room.locator(
#             'xpath=.//div[contains(@class,"premiumInfo")]'
#         )
#         if premium_locator.count() > 0:
#             premium = premium_locator.first.inner_text().strip()
#             choices.insert(0, premium)


#         # SLEEPS
#         adults = room.locator(
#             'xpath=.//i[contains(@class,"ic_adult")]'
#         ).count()

#         sleeps = f"{adults} Adults"


#         # promotion
#         promotion_locator = room.locator(
#             'xpath=(.//div[contains(@class,"promotionTag")])[1]//span'
#         )

#         if promotion_locator.count() > 0:
#             promotion = promotion_locator.first.inner_text().strip()
#         else:
#             promotion = ""


#         # discount
#         discount_locator = room.locator(
#             'xpath=(.//div[contains(@class,"discountTag")])[1]//span'
#         )

#         if discount_locator.count() > 0:
#             discount = discount_locator.first.inner_text().strip()
#         else:
#             discount = ""
            

#         # original price
#         original_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"deletePrice")]'
#         )

#         if original_price_locator.count() > 0:
#             original_price = original_price_locator.first.inner_text().strip()
#         else:
#             original_price = ""


#         # current price
#         current_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"displayPrice")]'
#         )

#         if current_price_locator.count() > 0:
#             current_price = current_price_locator.first.inner_text().strip()
#         else:
#             current_price = ""


#         # total price
#         total_price_locator = room.locator(
#             'xpath=.//div[contains(@class,"priceExplain")]'
#         )

#         if total_price_locator.count() > 0:
#             total_price = total_price_locator.first.inner_text().strip()
#         else:
#             total_price = ""


#         # availability
#         availability_locator = room.locator(
#             'xpath=.//div[contains(@class,"inspire")]'
#         )

#         if availability_locator.count() > 0:
#             availability = availability_locator.first.inner_text().strip()
#         else:
#             availability = ""

#         # room_token

#         room_token = room.get_attribute("data-saleroom-key") or ""

#         # ====================================
#         # FINAL RESULT
#         # ====================================

#         result = {
#             "Your Choices": choices,
#             "Sleeps": sleeps,
#             "Today's Price": {
#                 "Promotion": promotion,
#                 "Discount": discount,
#                 "Original Price": original_price,
#                 "Current Price": current_price,
#                 "Total Price": total_price,
#                 "Availability": availability,
#                 "Room Token": room_token
#             }
#         }

#         first_rooms.append(result)

#     return first_rooms , screenshot_index


# def trip_hotel_data():

#     save_folder = r"D:\vishal_kushvanshi\play_wright_pages\trip_single_hotel\hotel_screenshort"
#     os.makedirs(save_folder, exist_ok=True)

#     # save_folder = os.path.join(folder_path, "screenshots")
#     # # create screenshot folder
#     # os.makedirs(save_folder, exist_ok=True)


#     with sync_playwright() as p:

#         browser = p.chromium.launch(
#             channel="chrome",   # IMPORTANT
#             headless=False,
#             args=[
#                 "--disable-blink-features=AutomationControlled" # Used to pass Chrome startup arguments.
#             ]
#         )

#         context = browser.new_context(
#             viewport={"width": 1366, "height": 768},
#             user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",

#             # OPTIONAL
#             geolocation={"latitude": 28.6139, "longitude": 77.2090},
#             permissions=["geolocation"]   # AUTO ALLOW
#         )

#         page = context.new_page()

#         # page.add_init_script("""
#         #     Object.defineProperty(navigator, 'webdriver', {
#         #         get: () => undefined
#         #     })
#         # """)

#         # # country by suite by radisson 
#         url = "https://in.trip.com/hotels/guangzhou-hotel-detail-106339867/country-inn-suites-by-radisson-hotel/?checkin=2026-05-15&city=32&module=list&link=button&from_page=list&adult=1&checkout=2026-05-16"


#         ## url of new delhi 
#         # url = "https://in.trip.com/hotels/new-delhi-hotel-detail-2903893/roseate-house-new-delhi/?checkin=2026-05-15&city=495&module=list&link=button&from_page=list&adult=1&checkout=2026-05-16"

#         page.goto(url, wait_until="load", timeout=60000)


#         # =========================================================
#         # SCROLL UNTIL ELEMENT VISIBLE
#         # =========================================================



#         target_xpath = "//div[contains(@class,'commonRoomCard__BpNjl')]//span[contains(@class,'commonRoomCard-title')]"
#         total_height = page.evaluate("document.body.scrollHeight")
#         viewport_height = page.evaluate("window.innerHeight")
#         current_position = 0
#         screenshot_index = 1

#         while current_position < total_height:

#             # TAKE SCREENSHOT BEFORE SCROLL
#             screenshot_path = os.path.join(
#                 save_folder,
#                 f"scroll_screen_{screenshot_index}.png"
#             )

#             page.screenshot(path=screenshot_path)

#             # CHECK ELEMENT VISIBLE
#             locator = page.locator(f"xpath={target_xpath}")

#             if locator.count() > 0 :
#                 print("Room card visible")
#                 break

#             # if locator.count() > 0 and locator.first.is_visible():
#             #     print("Room card visible")
#             #     break

#             # SCROLL ONE SCREEN
#             page.evaluate(f"""
#                 window.scrollBy({{
#                     top: {viewport_height},
#                     behavior: 'smooth'
#                 }});
#             """)
            
#             # VERY SMALL WAIT
#             page.wait_for_timeout(10)
#             current_position += viewport_height

#             screenshot_index += 1

#             total_height = page.evaluate(
#                 "document.body.scrollHeight"
#             )


#         print("------scrape_rooms------------")
#         all_rooms = []

#         # hotel_location 
#         hotel_location = page.locator("h1").inner_text()

#         # all room cards 
#         page.wait_for_selector("xpath=//div[contains(@class,'commonRoomCard__BpNjl')]")

#         page.locator('//div//span[@class="mainRoomList-foldButton_text__yb3An"]').click()

#         # room cards
#         room_cards = page.locator(
#             "xpath=//div[contains(@class,'commonRoomCard__BpNjl')]"
#         )
        
#         room_count = room_cards.count()

#         print("hotel conut ; ", room_count)
#         for i in range(room_count):
#             room = room_cards.nth(i)

#             # room.scroll_into_view_if_needed()

#             screenshot_index += 1

#             # ROOM SCREENSHOT
#             room_screen = os.path.join(
#                 save_folder,
#                 f"scroll_screen_{screenshot_index}.png"
#             )

#             room.screenshot(path=room_screen)

#             # print(f"Room screenshot : {room_screen}")

#             # ==================================
#             # #--------room name and facilities -----------
#             # ==================================

#             room_fetures_detail , screenshot_index = room_detail(page, room, save_folder, screenshot_index)

#             room_data = {
#                 "hotel_location": hotel_location,
#                 "hotel_url": url,
#                 **room_fetures_detail
#             }


#             # ==================================
#             # #--------price detail -----------
#             # ==================================

#             first_rooms , screenshot_index = price_detail(room, save_folder, screenshot_index)
            
#             room_data["price_detail"] = first_rooms


#             all_rooms.append(room_data)
#             # break



#         # ==============================
#         # GO TO GUEST REVIEWS SECTION and scroll at the end.
#         # ==============================

#         guest_reviews = page.locator(
#             'xpath=//h2[@class="outerReviewList_reviewList-titleA__DDfbQ"]//span'
#         )

#         guest_reviews.scroll_into_view_if_needed()

#         # --------------------------method 2 for select GUEST REVIEWS-----------------------
#         # page.evaluate("""
#         #     document.querySelector(
#         #         'h2.outerReviewList_reviewList-titleA__DDfbQ'
#         #     ).scrollIntoView({
#         #         block: 'start'
#         #     })
#         # """)


#         viewport_height = page.evaluate(
#             "window.innerHeight"
#         )

#         total_height = page.evaluate(
#             "document.body.scrollHeight"
#         )

#         current_position = page.evaluate(
#             "window.scrollY"
#         )

#         screenshot_index += 1

#         # FAST SCROLL LOOP
#         previous_current = 0

#         while current_position < total_height:

#             # screenshot
#             screenshot_path = os.path.join(
#                 save_folder,
#                 f"scroll_screen_{screenshot_index}.png"
#             )

#             page.screenshot(path=screenshot_path)


#             # FASTEST SCROLL
#             page.evaluate(f"""
#                 window.scrollBy(0, {viewport_height});
#             """)

#             # VERY SMALL WAIT
#             page.wait_for_timeout(10)

#             # UPDATE VALUES
#             current_position = page.evaluate(
#                 "window.scrollY"
#             )

#             total_height = page.evaluate(
#                 "document.body.scrollHeight"
#             )

#             screenshot_index += 1

#             # END CHECK
#             if current_position >= total_height or previous_current == current_position:
#                 break

#             previous_current = current_position


#         print("Scrolling Completed")

        

#         with open("trip_hotel_suites2.json", "w", encoding='utf-8') as jsonf:
#             json.dump(all_rooms, jsonf, indent=4)

#         # insert data 
#         insert_single_hotel_detail_table(list_data = all_rooms)

#         # time.sleep(4)

#         browser.close()





