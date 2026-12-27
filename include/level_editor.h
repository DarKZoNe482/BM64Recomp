#ifndef __LEVEL_EDITOR_H__
#define __LEVEL_EDITOR_H__

#include <array>
#include <cstdint>
#include <filesystem>
#include <map>
#include <string>
#include <vector>

#include "level_layout.h"

// Custom battle levels: files in the levels folder, the one played on each stage, the RDRAM data the game side
// (patches/level.c) reads, and the level editor's session (a battle on the level's stage, src/ui/ui_level_editor.cpp).
namespace levels {
    struct Level {
        std::string name = "New level";
        int stage = 0;
        // Rules, -1 keeps the game's: minutes, Sudden Death, ghosts, start bombs, start fire, random soft blocks.
        std::array<int, 6> rules{ -1, -1, -1, -1, -1, -1 };
        std::array<uint32_t, 8> starts; // packed tiles (LEVEL_PACK), LEVEL_NONE = the stage's own
        std::map<uint32_t, int> tiles;  // packed tile (value 0) -> TILE_* kind
        std::map<uint32_t, int> items;  // packed tile (value 0) -> ITEM_*
        // Changed columns of the stage's shape: packed tile (layer 0, value 0) -> the SHAPE_* kind of every layer.
        std::map<uint32_t, std::vector<uint8_t>> shape;
        // Looks: packed tile (layer 0) -> the column (layer 0) whose top and sides it is drawn with.
        std::map<uint32_t, uint32_t> looks;
        Level() { starts.fill(LEVEL_NONE); }
    };

    struct LevelFile {
        std::string file;  // name in the levels folder
        std::string name;
        int stage;
        bool active;       // played on its stage
        bool extra;        // an extra stage in Stage Select
    };

    extern const char* const stage_names[LEVEL_STAGES];

    std::filesystem::path folder();
    std::vector<LevelFile> list();
    bool load(const std::string& file, Level& level);
    bool save(const std::string& file, const Level& level);
    std::string new_file_name(const std::string& name);
    bool remove(const std::string& file);
    // The level played on its stage (one per stage), or none.
    void set_active(const std::string& file, bool active);

    // An extra stage: Stage Select offers the level after the game's own stages (any number, EXTRA_MAX at most).
    void set_extra(const std::string& file, bool extra);

    // Stage Select's hooks (tools/eightslots/gen_patches.py). Its stage number runs on past the game's own stages.
    void select_opened(uint8_t* rdram, int32_t* last_stage); // it worked out its last stage: the extra ones follow
    void select_entered(uint8_t* rdram);                      // back from a battle on an extra stage: that one again
    void select_left(uint8_t* rdram);                         // the config gets the base stage, RDRAM the level
    int32_t select_base(uint8_t* rdram, int32_t stage);       // the stage whose preview an entry shows
    int32_t select_name(uint8_t* rdram, int32_t name);        // the name (address) of the entry shown

    // Stage Select's preview of the entry shown: the grid file to load for it (-1 when it is a stage as the game has
    // it), then that file's address; then the model its object is made from; then the object, once it is placed.
    int32_t preview_grid(uint8_t* rdram);
    void preview_loaded(uint8_t* rdram, uint32_t grid_file);
    uint32_t preview_model(uint8_t* rdram, uint32_t model);
    void fit_preview(uint8_t* rdram, uint32_t object);
    void begin_preview(uint8_t* rdram, uint32_t grid_file, int stage, const uint32_t* record, size_t words);
    void file_loaded(uint32_t address, uint32_t size); // the game loaded a file

    // RDRAM data: the active levels and the extra stages, for netplay's host to send; a client (and the host) plays the session's.
    std::vector<uint8_t> session_data();
    void set_session_data(const uint8_t* data, size_t size);

    // Called by the game at every controller poll (recomp_level_frame): copies new level data into RDRAM.
    void game_frame(uint8_t* rdram);
    // Called by the game once the grid has a level's shape (recomp_level_shape): rebuilds the stage model's display
    // lists to match it, or gives the stage its own back (src/game/level_shape.cpp).
    void build_shape(uint8_t* rdram);
    void shape_frame(uint8_t* rdram); // at every controller poll: builds again when the stage model moved

    // Players 5 to 8 as last chosen (types, menu levels, teams; 4 each), kept in players.json next to the levels'
    // folder and handed to the game in the level area's header (LH_EXTRA). Not saved in a netplay session.
    void save_extra_players(const int32_t* values);

    // The editor session: started with BM64_LEVEL_EDIT=<file> (restart.h), the level is edited on its stage.
    bool editor_session();
    void start_editor(const std::string& file); // starts the program again into the editor
    void leave_editor();                         // starts the program again into the game

    namespace editor {
        // Raise / Lower move a column's top floor a layer, Ramp (value: SHAPE_RAMP_*) makes the top a ramp up to the
        // next layer, Flat makes it a floor again, Hole takes the whole column away.
        // LookPick takes the column under the cursor as the look, LookPaint gives columns that look.
        enum class Tool { Free, Random, Soft, Hard, Start, Item, Erase, Raise, Lower, Ramp, Flat, Hole, LookPick, LookPaint };
        bool shape_tool(Tool tool);
        struct Status {
            bool ready = false;       // the stage is set up
            bool has_cursor = false;
            uint32_t cursor = LEVEL_NONE;
            std::string tile_text;    // what the tile under the cursor is
            bool dirty = false;       // changed since the last save
        };
        struct Label {
            std::string text;
            float x, y;              // window pixels
            uint32_t color;
        };

        Level& level();
        const std::string& file();
        Status status();
        // Mouse at window pixels (window width x height): the tile under it becomes the cursor.
        void hover(float x, float y, float width, float height);
        void leave_view();
        // Applies a tool at the cursor (stroke: one undo step for a drag).
        void begin_stroke();
        void apply(Tool tool, int value, bool erase);
        void end_stroke();
        void set_symmetry(int symmetry); // bits: 1 mirror x, 2 mirror z
        // The panel covers this many pixels on the right of a window this big: the stage is drawn next to it.
        void set_panel(float panel, float width, float height);
        // Zoom: by factor around the window pixel (x, y); pan: by a mouse move of (dx, dy) pixels; back to the whole stage.
        void zoom_view(float factor, float x, float y, float width, float height);
        void pan_view(float dx, float dy, float height);
        void reset_view();
        int symmetry();
        void undo();
        void redo();
        bool can_undo();
        bool can_redo();
        void set_rule(int rule, int value);
        void set_name(const std::string& name);
        bool save();
        // Start numbers and items as text over the view.
        std::vector<Label> labels(float width, float height);
    }
}

#endif
