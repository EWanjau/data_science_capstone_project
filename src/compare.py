from load import RAW_CSV_FILE
from extract import (BASE_URL,SLEEP_BETWEEN_PAGES,RESTART_EVERY_PAGES,FAILED_PAGES_FILE,FIELDNAMES,create_driver,
                     wait_for_listings, get_start_page,get_total_pages,go_to_page,MAX_PAGES,scrape_page,WebDriverWait,WAIT_TIMEOUT,time,csv)

# Main: Everything starts here
def main():
    """
    Run the full scraping workflow and write scraped listings to CSV.
    """
    start_page, append_mode = get_start_page()

    driver = create_driver()
    wait = WebDriverWait(driver, WAIT_TIMEOUT)

    driver.get(BASE_URL)
    wait_for_listings(driver, wait)

    total_pages = get_total_pages(driver)

    if MAX_PAGES is not None:
        total_pages = min(total_pages, start_page + MAX_PAGES)

    failed_pages = []
    total_scraped = 0

    file_mode = "a" if append_mode else "w"

    with open(RAW_CSV_FILE, file_mode, newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)

        if not append_mode:
            writer.writeheader()

        for page in range(start_page, total_pages):
            try:
                print(f"Scraping page {page + 1} of {total_pages}...")

                go_to_page(driver, wait, page)

                page_cars = scrape_page(driver)
                writer.writerows(page_cars)
                csv_file.flush()

                total_scraped += len(page_cars)

                print(f"  > {len(page_cars)} cars | Total new: {total_scraped}")

                if SLEEP_BETWEEN_PAGES:
                    time.sleep(SLEEP_BETWEEN_PAGES)

                if (page + 1) % RESTART_EVERY_PAGES == 0:
                    print("  Restarting browser to free memory...")
                    driver.quit()
                    driver = create_driver()
                    wait = WebDriverWait(driver, WAIT_TIMEOUT)

            except Exception as e:
                print(f"  [!] Failed on page {page + 1}: {e}")
                failed_pages.append(page + 1)

                try:
                    driver.quit()
                except Exception:
                    pass

                driver = create_driver()
                wait = WebDriverWait(driver, WAIT_TIMEOUT)
                continue

    driver.quit()

    print(f"\nDone! {total_scraped} new records saved to {RAW_CSV_FILE}")

    if failed_pages:
        with open(FAILED_PAGES_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(map(str, failed_pages)))

        print(f"Failed pages saved to {FAILED_PAGES_FILE}: {failed_pages}")


if __name__ == "__main__":
    main()
