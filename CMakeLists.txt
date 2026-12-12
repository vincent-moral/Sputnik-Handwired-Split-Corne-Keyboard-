# The profile-morph behavior (BUG-8). Only the central half (the left one)
# runs the keymap, as for ZMK's own behaviors in zmk/app/CMakeLists.txt.
if ((NOT CONFIG_ZMK_SPLIT) OR CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
  target_sources_ifdef(CONFIG_ZMK_BEHAVIOR_PROFILE_MORPH app PRIVATE src/behaviors/behavior_profile_morph.c)
endif()
