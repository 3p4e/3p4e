// Studio previz for the Technogym "First Stroke" concept (generic reformer blocks, NOT product geometry).
// Five shots of 5 s at 24 fps = 600 frames. Mirrors projects/b2b-studio/technogym/first_stroke_jobs.json (fs01..fs05).
#include "cinebox.hpp"
using namespace cb;

Film film() {
    return {"first_stroke", "First Stroke (generic previz)", 24, {
        {120, 24, "fs01 Empty studio"}, {120, 85, "fs02 Casing detail"}, {120, 35, "fs03 Carriage at rest"},
        {120, 35, "fs04 The stroke"},   {120, 70, "fs05 Last inch"}
    }};
}

static float carriageX(const Frame& f) {              // carriage position along the rail
    if (f.shot < 4) return .35f;
    if (f.shot == 4) return .35f + 3.0f * smooth(.12f, .92f, f.u);
    return 3.35f + .22f * smooth(0, .8f, f.u);        // slows through the last inch
}

void draw(Scene& s, const Frame& f) {
    const V lamp = {1.0f, .9f, -1.6f};
    float cx = carriageX(f);
    V eye, tgt;
    switch (f.shot) {
        case 1: eye = mix(V{-2.4f, 1.5f, 7.5f}, V{-2.0f, 1.45f, 7.0f}, f.u); tgt = {2.0f, .5f, 0}; break;      // locked wide, tiny drift
        case 2: eye = mix(V{.2f, .75f, 1.3f}, V{2.6f, .75f, 1.3f}, f.u); tgt = eye + V{0, -.12f, -1.0f}; break;  // macro slide along casing
        case 3: eye = {1.8f, .55f, 3.4f}; tgt = {1.8f, .45f, 0}; break;                                          // static low profile
        case 4: eye = {cx + .4f, .5f, 3.0f}; tgt = {cx + .2f, .45f, 0}; break;                                  // tracking with the carriage
        default: eye = mix(V{3.9f, .5f, 2.1f}, V{3.7f, .5f, 1.9f}, f.u); tgt = {3.55f, .45f, 0}; break;        // tight on the end of the rail
    }
    float dawn = f.shot == 5 ? .3f * f.u : 0;
    Sky sky; sky.zenith = rgb(0x0f2038) + V{20, 24, 24} * dawn; sky.horizon = rgb(0x294870) + V{40, 30, 10} * dawn; sky.haze = rgb(0x1b2f4e); sky.fog = .004f;
    s.lookAt(eye, tgt, f.lens);
    s.clear(sky);
    s.ground(0, rgb(0x6a7280));                                                      // pale floor in blue light
    s.box({2.0f, 3.0f, -3.2f}, {12, 6, .2f}, rgb(0x3a5578));                           // back wall in blue window light
    s.box({-1.5f, 2.0f, -3.05f}, {2.4f, 2.6f, .05f}, rgb(0x1b3a66), 0, .5f);           // window glow
    // generic reformer: warm metal frame, speckled casing, rail, carriage
    s.box({2.0f, .22f, 0}, {4.4f, .34f, .75f}, rgb(0xc9c2b4));                         // casing
    s.box({2.0f, .43f, .3f}, {4.4f, .06f, .07f}, rgb(0xd9a679));                       // rail left (warm metal)
    s.box({2.0f, .43f, -.3f}, {4.4f, .06f, .07f}, rgb(0xd9a679));                      // rail right
    s.box({-.05f, .6f, 0}, {.1f, .5f, .8f}, rgb(0xd9a679));                            // head frame
    s.box({4.25f, .6f, 0}, {.1f, .5f, .8f}, rgb(0xd9a679));                            // foot frame
    s.box({cx, .52f, 0}, {.85f, .1f, .62f}, rgb(0xe8dcc8));                            // carriage
    s.rod({cx - .25f, .58f, .3f}, {cx - .25f, .95f, .3f}, .025f, rgb(0xd9a679));       // handle posts
    s.rod({cx - .25f, .58f, -.3f}, {cx - .25f, .95f, -.3f}, .025f, rgb(0xd9a679));
    s.rod({cx - .25f, .95f, .3f}, {cx - .25f, .95f, -.3f}, .025f, rgb(0xd9a679));
    if (f.shot == 4) s.oval({cx - .25f, 1.0f, 0}, {.09f, .06f, .12f}, rgb(0xc98f6b), 10, 6);   // hand on the handle
    // the one warm lamp
    s.box({lamp.x, .35f, lamp.z}, {.5f, .7f, .5f}, rgb(0x5a4636));                    // low table
    s.oval(lamp, {.14f, .14f, .14f}, rgb(0xffb15a), 12, 8, 1.0f);
    s.glow(lamp, .9f, rgb(0xff9a4a), 1.2f + .08f * sinf(f.time * 17.f));
}
