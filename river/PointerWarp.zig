// SPDX-FileCopyrightText: © 2026 The River Developers
// SPDX-License-Identifier: GPL-3.0-only

//! pointer-warp-v1: a client moves the pointer to a position on one of its
//! surfaces. wlroots 0.20 has no implementation of this protocol, it is
//! implemented here.

const PointerWarp = @This();

const std = @import("std");
const wayland = @import("wayland");
const wl = wayland.server.wl;
const wp = wayland.server.wp;
const wlr = @import("wlroots");

const server = &@import("main.zig").server;

const Seat = @import("Seat.zig");

const log = std.log.scoped(.input);

global: *wl.Global,

server_destroy: wl.Listener(*wl.Server) = .init(handleServerDestroy),

pub fn init(pointer_warp: *PointerWarp) !void {
    pointer_warp.* = .{
        .global = try wl.Global.create(server.wl_server, wp.PointerWarpV1, 1, ?*anyopaque, null, bind),
    };
    server.wl_server.addDestroyListener(&pointer_warp.server_destroy);
}

fn handleServerDestroy(listener: *wl.Listener(*wl.Server), _: *wl.Server) void {
    const pointer_warp: *PointerWarp = @fieldParentPtr("server_destroy", listener);
    pointer_warp.global.destroy();
}

fn bind(client: *wl.Client, _: ?*anyopaque, version: u32, id: u32) void {
    const object = wp.PointerWarpV1.create(client, version, id) catch {
        client.postNoMemory();
        log.err("out of memory", .{});
        return;
    };
    object.setHandler(?*anyopaque, handleRequest, null, null);
}

fn handleRequest(
    object: *wp.PointerWarpV1,
    request: wp.PointerWarpV1.Request,
    _: ?*anyopaque,
) void {
    switch (request) {
        .destroy => object.destroy(),
        .warp_pointer => |args| {
            // Null if the wl_pointer is inert (its seat lost the capability)
            const seat_client = wlr.Seat.Client.fromWlPointer(args.pointer) orelse return;
            const seat: *Seat = @ptrCast(@alignCast(seat_client.seat.data));
            const surface = wlr.Surface.fromWlSurface(args.surface);

            if (!seat_client.validateEventSerial(args.serial)) {
                log.debug("pointer warp rejected: invalid serial", .{});
                return;
            }

            seat.cursor.warpFromClient(seat_client, surface, args.x.toDouble(), args.y.toDouble());
        },
    }
}
