$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, vendor/omni/config/common.mk)

PRODUCT_DEVICE := X625C
PRODUCT_NAME := omni_X625C
PRODUCT_BRAND := Infinix
PRODUCT_MODEL := Infinix X625C
PRODUCT_MANUFACTURER := INFINIX MOBILITY LIMITED
