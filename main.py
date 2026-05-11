
from single_hotel_data import *
import time
from store_data_database import *
import asyncio
# from fetch_product_detail_response import *
# from product_detail_using_file import *

def main():

    # create table 
    create_single_hotel_detail_table()

    # # # ----------1 get main json response to find product url -----------
    # trip_hotel_data()

    # async method using
    # RUN
    asyncio.run(trip_hotel_data())

    










if __name__ == "__main__":
    start_time = time.time()
    main()
    print("time difference  : ", time.time() - start_time)

