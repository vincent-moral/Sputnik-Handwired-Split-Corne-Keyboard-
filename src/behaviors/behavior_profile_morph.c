/*
 * Profile morph (BUG-8): one key, two bindings, chosen by the selected
 * Bluetooth profile when the key is pressed: the second binding while it
 * is `profile`, the first otherwise. Modelled on ZMK's
 * behavior_mod_morph.c (pinned ZMK, config/west.yml), which chooses by
 * the modifiers held instead.
 *
 * Why: the user's PCs run different AZERTY variants (fr basic at home,
 * fr latin9 at work) that type ` from different keys, and each PC has
 * its own Bluetooth profile, so the profile says which layout is on the
 * other end. ZMK saves the selected profile: it survives sleep.
 *
 * The profile counts even over USB: with ZMK's default output setting
 * (USB first, endpoints.c; the keymap has no &out key to change it), it
 * types over a USB cable whenever one is plugged in, so charging at work
 * would otherwise bring the dead key back. A host on USB alone gets the binding of the profile
 * selected at the time.
 *
 * SPDX-License-Identifier: MIT
 */

#define DT_DRV_COMPAT zmk_behavior_profile_morph

#include <errno.h>
#include <stddef.h>
#include <zephyr/device.h>
#include <zephyr/devicetree.h>
#include <zephyr/sys/util_macro.h>
#include <zephyr/toolchain.h>
#include <drivers/behavior.h>
#include <zephyr/logging/log.h>
#include <zmk/behavior.h>
#include <zmk/ble.h>

LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

#if DT_HAS_COMPAT_STATUS_OKAY(DT_DRV_COMPAT)

struct behavior_profile_morph_config {
    struct zmk_behavior_binding normal_binding;
    struct zmk_behavior_binding morph_binding;
    int profile;
};

struct behavior_profile_morph_data {
    /* Released as pressed, even if the profile changes in between. */
    const struct zmk_behavior_binding *pressed_binding;
};

static int on_profile_morph_binding_pressed(struct zmk_behavior_binding *binding,
                                            struct zmk_behavior_binding_event event) {
    const struct device *dev = zmk_behavior_get_binding(binding->behavior_dev);
    const struct behavior_profile_morph_config *cfg = dev->config;
    struct behavior_profile_morph_data *data = dev->data;

    if (data->pressed_binding != NULL) {
        LOG_ERR("Can't press the same profile-morph twice");
        return -ENOTSUP;
    }

#if IS_ENABLED(CONFIG_ZMK_BLE)
    bool morph = zmk_ble_active_profile_index() == cfg->profile;
#else
    bool morph = false;
#endif
    data->pressed_binding = morph ? &cfg->morph_binding : &cfg->normal_binding;
    return zmk_behavior_invoke_binding(data->pressed_binding, event, true);
}

static int on_profile_morph_binding_released(struct zmk_behavior_binding *binding,
                                             struct zmk_behavior_binding_event event) {
    const struct device *dev = zmk_behavior_get_binding(binding->behavior_dev);
    struct behavior_profile_morph_data *data = dev->data;

    if (data->pressed_binding == NULL) {
        LOG_ERR("Profile-morph already released");
        return -ENOTSUP;
    }

    const struct zmk_behavior_binding *pressed_binding = data->pressed_binding;
    data->pressed_binding = NULL;
    return zmk_behavior_invoke_binding(pressed_binding, event, false);
}

static const struct behavior_driver_api behavior_profile_morph_driver_api = {
    .binding_pressed = on_profile_morph_binding_pressed,
    .binding_released = on_profile_morph_binding_released,
#if IS_ENABLED(CONFIG_ZMK_BEHAVIOR_METADATA)
    .get_parameter_metadata = zmk_behavior_get_empty_param_metadata,
#endif
};

#define _TRANSFORM_ENTRY(idx, node)                                                                \
    {                                                                                              \
        .behavior_dev = DEVICE_DT_NAME(DT_INST_PHANDLE_BY_IDX(node, bindings, idx)),               \
        .param1 = COND_CODE_0(DT_INST_PHA_HAS_CELL_AT_IDX(node, bindings, idx, param1), (0),       \
                              (DT_INST_PHA_BY_IDX(node, bindings, idx, param1))),                  \
        .param2 = COND_CODE_0(DT_INST_PHA_HAS_CELL_AT_IDX(node, bindings, idx, param2), (0),       \
                              (DT_INST_PHA_BY_IDX(node, bindings, idx, param2))),                  \
    }

#if IS_ENABLED(CONFIG_ZMK_BLE)
#define PM_ASSERT_PROFILE(n)                                                                       \
    BUILD_ASSERT(DT_INST_PROP(n, profile) >= 0 &&                                                  \
                     DT_INST_PROP(n, profile) < ZMK_BLE_PROFILE_COUNT,                             \
                 "profile-morph: no such Bluetooth profile");
#else
#define PM_ASSERT_PROFILE(n)
#endif

#define PM_INST(n)                                                                                 \
    BUILD_ASSERT(DT_INST_PROP_LEN(n, bindings) == 2, "profile-morph takes two bindings");          \
    PM_ASSERT_PROFILE(n)                                                                           \
    static const struct behavior_profile_morph_config behavior_profile_morph_config_##n = {        \
        .normal_binding = _TRANSFORM_ENTRY(0, n),                                                  \
        .morph_binding = _TRANSFORM_ENTRY(1, n),                                                   \
        .profile = DT_INST_PROP(n, profile),                                                       \
    };                                                                                             \
    static struct behavior_profile_morph_data behavior_profile_morph_data_##n = {};                \
    BEHAVIOR_DT_INST_DEFINE(                                                                       \
        n, NULL, NULL, &behavior_profile_morph_data_##n, &behavior_profile_morph_config_##n,       \
        POST_KERNEL, CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &behavior_profile_morph_driver_api);

DT_INST_FOREACH_STATUS_OKAY(PM_INST)

#endif
