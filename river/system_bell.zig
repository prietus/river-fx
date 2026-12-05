// SPDX-FileCopyrightText: © 2026 Carlos Prieto Ortiz
// SPDX-License-Identifier: GPL-3.0-only

//! wlroots' xdg-system-bell-v1 (wlr/types/wlr_xdg_system_bell_v1.h), which
//! zig-wlroots does not have.

const wlr = @import("wlroots");
const wl = @import("wayland").server.wl;

pub const XdgSystemBellV1 = extern struct {
    global: *wl.Global,

    events: extern struct {
        destroy: wl.Signal(void),
        ring: wl.Signal(*RingEvent),
    },

    private: extern struct {
        display_destroy: wl.Listener(void),
    },

    pub const RingEvent = extern struct {
        client: *wl.Client,
        /// The surface the bell is rung for, if the client said one.
        surface: ?*wlr.Surface,
    };

    extern fn wlr_xdg_system_bell_v1_create(server: *wl.Server, version: u32) ?*XdgSystemBellV1;
    pub fn create(server: *wl.Server, version: u32) !*XdgSystemBellV1 {
        return wlr_xdg_system_bell_v1_create(server, version) orelse error.OutOfMemory;
    }
};
