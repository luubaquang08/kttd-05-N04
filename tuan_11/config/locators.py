from selenium.webdriver.common.by import By


M1_SEARCH = {
    "search_input": (
        By.NAME, "search"
    ),

    "product_links": (
        By.CSS_SELECTOR,
        "a.block.px-2"
    )
}

M2_PRODUCT_DETAIL = {
    "product_name": (
        By.CSS_SELECTOR,
        "[data-test='product_name']"
    ),

    "price": (
        By.CSS_SELECTOR,
        "[data-test='price']"
    ),

    "original_price": (
        By.CSS_SELECTOR,
        "[data-test='strike_price']"
    ),

    "unit": (
        By.CSS_SELECTOR,
        "[data-test='unit']"
    ),

    "quantity": (
        By.CSS_SELECTOR,
        "input[type='number'].text-center"
    ),

    "add_to_cart": (
        By.XPATH,
        "//button[normalize-space()='Chọn mua']"
    ),

    "find_pharmacy": (
        By.XPATH,
        "//button[normalize-space()='Tìm nhà thuốc']"
    )
}

M3_CART = {
    "product_item": (
        By.CSS_SELECTOR,
        "div.divide-divider-1pt > div"
    ),

    "quantity": (
        By.CSS_SELECTOR,
        "input[inputmode='numeric']"
    ),

    "remove_button": (
        By.CSS_SELECTOR,
        "button.text-gray-6[aria-haspopup='dialog']"
    ),

    "total_price": (
        By.XPATH,
        "//span[normalize-space()='Thành tiền']/following-sibling::div//span[contains(@class,'text-text-focus')]"
    ),

    "checkout_button": (
        By.XPATH,
        "//button[contains(., 'Mua hàng') or contains(., 'Thanh toán')]"
    )
}

M4_DELIVERY = {
    "receiver_name": (
        By.XPATH,
        "//div[contains(@class,'pl-6')]//span[contains(@class,'text-text-primary')]"
    ),

    "receiver_phone": (
        By.XPATH,
        "//div[contains(@class,'pl-6')]//span[contains(@class,'text-text-secondary')]"
    ),

    "delivery_address": (
        By.CSS_SELECTOR,
        "div.space-y-1 > p.font-semibold"
    ),

    "continue_button": (
        By.XPATH,
        "//button[contains(., 'Tiếp tục') or contains(., 'Giao đến địa chỉ này')]"
    )
}

M5_CHECKOUT = {
    "cod_option": (
        By.XPATH,
        "//label[contains(., 'Thanh toán tiền mặt khi nhận hàng')]/preceding-sibling::button[@role='checkbox']"
    ),

    "total_price": (
        By.XPATH,
        "//span[normalize-space()='Thành tiền']/following-sibling::div//span[contains(@class,'text-text-focus')]"
    ),

    "confirm_order": (
        By.XPATH,
        "//button[contains(., 'Hoàn tất') or contains(., 'Đặt hàng')]"
    ),

    "order_id": (
        By.CSS_SELECTOR,
        "[data-testid='order_id'], .order-code"
    )
}