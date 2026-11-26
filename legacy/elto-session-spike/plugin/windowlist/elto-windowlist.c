/*
 * elto-windowlist - standalone window-list helper for the ElTo session.
 *
 * Prints JSON-lines window events on stdout:
 *   {"event":"add","uuid":"..."}
 *   {"event":"title","uuid":"...","title":"..."}
 *   {"event":"appid","uuid":"...","appid":"..."}
 *   {"event":"state","uuid":"...","flags":N}
 *   {"event":"close","uuid":"..."}
 * Accepts "activate <uuid>" lines on stdin.
 *
 * Protocol: org_kde_plasma_window_management (plasma-wayland-protocols v16).
 * Based on spike/pwm.c. UNVERIFIED: not yet run inside a KWin VM.
 */

#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <poll.h>
#include <unistd.h>
#include <wayland-client.h>

#include "plasma-window-management-client-protocol.h"

#define PWM_VERSION 16

struct window_entry {
    struct org_kde_plasma_window *window;
    char *uuid;
    struct window_entry *next;
};

static struct wl_display *display;
static struct org_kde_plasma_window_management *manager;
static struct window_entry *windows;

/* ---------- JSON helpers ---------- */

static void json_escape(const char *s)
{
    const unsigned char *p;
    for (p = (const unsigned char *)s; *p; p++) {
        switch (*p) {
        case '"':  fputs("\\\"", stdout); break;
        case '\\': fputs("\\\\", stdout); break;
        case '\n': fputs("\\n", stdout);  break;
        case '\r': fputs("\\r", stdout);  break;
        case '\t': fputs("\\t", stdout);  break;
        default:
            if (*p < 0x20)
                printf("\\u%04x", *p);
            else
                putchar(*p);
        }
    }
}

static void print_string_field(const char *key, const char *value)
{
    printf(",\"%s\":\"", key);
    json_escape(value);
    putchar('"');
}

static void print_event_head(const char *event, const char *uuid)
{
    printf("{\"event\":\"%s\",\"uuid\":\"", event);
    json_escape(uuid);
    putchar('"');
}

/* ---------- per-window listener ---------- */

static void title_changed(void *data, struct org_kde_plasma_window *w,
                          const char *title)
{
    struct window_entry *e = data;
    (void)w;
    print_event_head("title", e->uuid);
    print_string_field("title", title);
    fputs("}\n", stdout);
    fflush(stdout);
}

static void app_id_changed(void *data, struct org_kde_plasma_window *w,
                           const char *app_id)
{
    struct window_entry *e = data;
    (void)w;
    print_event_head("appid", e->uuid);
    print_string_field("appid", app_id);
    fputs("}\n", stdout);
    fflush(stdout);
}

static void state_changed(void *data, struct org_kde_plasma_window *w,
                          uint32_t flags)
{
    struct window_entry *e = data;
    (void)w;
    print_event_head("state", e->uuid);
    printf(",\"flags\":%u}\n", flags);
    fflush(stdout);
}

static void initial_state(void *data, struct org_kde_plasma_window *w)
{
    /* Individual events already arrived; nothing extra to print. */
    (void)data;
    (void)w;
}

static struct window_entry **find_link(const char *uuid)
{
    struct window_entry **p = &windows;
    while (*p && strcmp((*p)->uuid, uuid) != 0)
        p = &(*p)->next;
    return p;
}

static void unmapped(void *data, struct org_kde_plasma_window *w)
{
    struct window_entry *e = data;
    struct window_entry **link;
    (void)w;
    print_event_head("close", e->uuid);
    fputs("}\n", stdout);
    fflush(stdout);
    org_kde_plasma_window_destroy(e->window);
    link = find_link(e->uuid);
    if (*link == e)
        *link = e->next;
    free(e->uuid);
    free(e);
}

/* libwayland aborts if a listener member for a received event is NULL, so every
 * slot is first filled with a no-op (init_listeners), then ours are set. */
static void noop(void) {}
static struct org_kde_plasma_window_listener window_listener;

/* ---------- manager listener ---------- */

static void window_with_uuid_cb(void *data,
                                struct org_kde_plasma_window_management *m,
                                uint32_t id, const char *uuid)
{
    struct org_kde_plasma_window *w;
    struct window_entry *e;
    (void)data;
    (void)m;
    (void)id;

    w = org_kde_plasma_window_management_get_window_by_uuid(manager, uuid);
    if (!w)
        return;
    e = calloc(1, sizeof(*e));
    if (!e) {
        org_kde_plasma_window_destroy(w);
        return;
    }
    e->uuid = strdup(uuid);
    if (!e->uuid) {
        free(e);
        org_kde_plasma_window_destroy(w);
        return;
    }
    e->window = w;
    e->next = windows;
    windows = e;
    org_kde_plasma_window_add_listener(w, &window_listener, e);

    print_event_head("add", e->uuid);
    fputs("}\n", stdout);
    fflush(stdout);
}

static struct org_kde_plasma_window_management_listener manager_listener;

static void init_listeners(void)
{
    size_t i;
    for (i = 0; i < sizeof(window_listener) / sizeof(void *); i++)
        ((void (**)(void))&window_listener)[i] = noop;
    for (i = 0; i < sizeof(manager_listener) / sizeof(void *); i++)
        ((void (**)(void))&manager_listener)[i] = noop;
    window_listener.title_changed = title_changed;
    window_listener.app_id_changed = app_id_changed;
    window_listener.state_changed = state_changed;
    window_listener.initial_state = initial_state;
    window_listener.unmapped = unmapped;
    manager_listener.window_with_uuid = window_with_uuid_cb;
}

/* ---------- registry ---------- */

static void registry_global(void *data, struct wl_registry *registry,
                            uint32_t name, const char *interface,
                            uint32_t version)
{
    (void)data;
    if (strcmp(interface, org_kde_plasma_window_management_interface.name) != 0)
        return;
    if (version > PWM_VERSION)
        version = PWM_VERSION;
    manager = wl_registry_bind(registry, name,
                               &org_kde_plasma_window_management_interface,
                               version);
    org_kde_plasma_window_management_add_listener(manager, &manager_listener,
                                                  NULL);
}

static void registry_global_remove(void *data, struct wl_registry *registry,
                                   uint32_t name)
{
    (void)data;
    (void)registry;
    (void)name;
}

static const struct wl_registry_listener registry_listener = {
    .global = registry_global,
    .global_remove = registry_global_remove,
};

/* ---------- stdin commands ---------- */

static void handle_command(char *line)
{
    char *nl = strchr(line, '\n');
    const char *uuid;
    struct window_entry *e;

    if (nl)
        *nl = '\0';
    if (strncmp(line, "activate ", 9) != 0)
        return;
    uuid = line + 9;
    if (!*uuid)
        return;
    e = *find_link(uuid);
    if (!e)
        return;
    org_kde_plasma_window_set_state(e->window,
                                    ORG_KDE_PLASMA_WINDOW_MANAGEMENT_STATE_ACTIVE,
                                    ORG_KDE_PLASMA_WINDOW_MANAGEMENT_STATE_ACTIVE);
    wl_display_flush(display);
}

/* ---------- main ---------- */

int main(void)
{
    struct wl_registry *registry;
    struct pollfd fds[2];

    init_listeners();
    display = wl_display_connect(NULL);
    if (!display) {
        fprintf(stderr, "elto-windowlist: cannot connect to Wayland display\n");
        return 1;
    }
    registry = wl_display_get_registry(display);
    wl_registry_add_listener(registry, &registry_listener, NULL);
    wl_display_roundtrip(display);
    if (!manager) {
        fprintf(stderr,
                "elto-windowlist: org_kde_plasma_window_management not available\n");
        return 1;
    }
    wl_display_roundtrip(display); /* initial window set */

    fds[0].fd = wl_display_get_fd(display);
    fds[0].events = POLLIN;
    fds[1].fd = STDIN_FILENO;
    fds[1].events = POLLIN;

    for (;;) {
        while (wl_display_prepare_read(display) != 0)
            wl_display_dispatch_pending(display);
        wl_display_flush(display);
        if (poll(fds, 2, -1) < 0) {
            wl_display_cancel_read(display);
            break;
        }
        if (fds[0].revents & POLLIN)
            wl_display_read_events(display);
        else
            wl_display_cancel_read(display);
        wl_display_dispatch_pending(display);
        if (fds[1].revents & POLLIN) {
            char line[1024];
            if (!fgets(line, sizeof(line), stdin))
                fds[1].fd = -1; /* stdin closed: keep listing windows */
            else
                handle_command(line);
        }
    }
    return 0;
}
