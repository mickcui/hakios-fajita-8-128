"""Compile and run GCC+ASan/UBSan host tests for U3 hakios.cache_migrate.h."""

import subprocess
import sys
import tempfile
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
HEADER_DIR = WORKSPACE / "hakios-xnu-kernel/userland/src"

HARNESS_C = r'''
#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include "hakios.cache_migrate.h"

static void
host_empty_tree(const char *path, int depth)
{
	DIR *d;
	struct dirent *de;
	char child[1024];
	struct stat st;

	if (depth > 32) {
		return;
	}
	d = opendir(path);
	if (!d) {
		return;
	}
	while ((de = readdir(d)) != NULL) {
		if (strcmp(de->d_name, ".") == 0 || strcmp(de->d_name, "..") == 0) {
			continue;
		}
		snprintf(child, sizeof(child), "%s/%s", path, de->d_name);
		if (lstat(child, &st) == 0 && S_ISDIR(st.st_mode)) {
			host_empty_tree(child, depth + 1);
			rmdir(child);
		} else {
			unlink(child);
		}
	}
	closedir(d);
}

static int
host_iter_dir(const char *dir_path, hakios_dir_cb_fn cb, void *ctx)
{
	DIR *d = opendir(dir_path);
	struct dirent *de;
	if (!d) {
		return -1;
	}
	while ((de = readdir(d)) != NULL) {
		if (strcmp(de->d_name, ".") == 0 || strcmp(de->d_name, "..") == 0) {
			continue;
		}
		cb(de->d_name, ctx);
	}
	closedir(d);
	return 0;
}

static void
mkpath(const char *p)
{
	char tmp[512];
	snprintf(tmp, sizeof(tmp), "%s", p);
	for (char *s = tmp + 1; *s; s++) {
		if (*s == '/') {
			*s = 0;
			mkdir(tmp, 0755);
			*s = '/';
		}
	}
	mkdir(tmp, 0755);
}

static void
write_text(const char *p, const char *s)
{
	int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
	assert(fd >= 0);
	assert(write(fd, s, strlen(s)) == (ssize_t)strlen(s));
	close(fd);
}

static int
exists(const char *p)
{
	struct stat st;
	return lstat(p, &st) == 0;
}

int
main(int argc, char **argv)
{
	assert(argc == 2);
	const char *root = argv[1];
	char var[256], apps[256], app1[320], app2[320], plist[256], photo[320], app[320];
	char lsd[320], metal[320], mob_cs[512], sys_cs[512], sys_keep[512], sym_target[320], sym_link[320];
	char id_cs[512], grp_icons[512], grp_lsd[512], icon_state[512], fb_db[512];
	int cleared = -1, rc;

	snprintf(var, sizeof(var), "%s/var", root);
	snprintf(apps, sizeof(apps), "%s/Applications", root);
	snprintf(app1, sizeof(app1), "%s/Files.app", apps);
	snprintf(app2, sizeof(app2), "%s/Tips.app", apps);
	snprintf(plist, sizeof(plist), "%s/SystemVersion.plist", root);
	snprintf(photo, sizeof(photo), "%s/mobile/Media/DCIM/photo.jpg", var);
	snprintf(app, sizeof(app), "%s/containers/Data/Application/app.dat", var);
	snprintf(lsd, sizeof(lsd), "%s/db/lsd/store.db", var);
	snprintf(metal, sizeof(metal), "%s/mobile/Library/Caches/com.apple.metal/shader.bin", var);
	snprintf(mob_cs, sizeof(mob_cs), "%s/mobile/Library/Caches/com.apple.LaunchServices-123.csstore", var);
	snprintf(sys_cs, sizeof(sys_cs), "%s/containers/Data/System/UUID-LSD/Library/Caches/com.apple.LaunchServices-456.csstore", var);
	snprintf(sys_keep, sizeof(sys_keep), "%s/containers/Data/System/UUID-LSD/Library/Caches/keep.plist", var);
	snprintf(id_cs, sizeof(id_cs), "%s/mobile/Containers/Data/InternalDaemon/UUID-501/Library/Caches/com.apple.LaunchServices-789.csstore", var);
	snprintf(grp_icons, sizeof(grp_icons), "%s/containers/Shared/SystemGroup/systemgroup.com.apple.lsd.iconscache/Library/Caches/com.apple.IconsCache/icon.bin", var);
	snprintf(grp_lsd, sizeof(grp_lsd), "%s/containers/Shared/SystemGroup/UUID-GRP/Library/Caches/com.apple.lsdidentifiers.plist", var);
	snprintf(icon_state, sizeof(icon_state), "%s/mobile/Library/SpringBoard/IconState.plist", var);
	snprintf(fb_db, sizeof(fb_db), "%s/mobile/Library/FrontBoard/applicationState.db", var);
	snprintf(sym_target, sizeof(sym_target), "%s/outside_secret.txt", root);
	snprintf(sym_link, sizeof(sym_link), "%s/mobile/Library/Caches/com.apple.IconsCache", var);

	mkpath(var);
	mkpath(app1);
	mkpath(app2);
	{
		char d[512];
		snprintf(d, sizeof(d), "%s/mobile/Media/DCIM", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/containers/Data/Application", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/containers/Data/System/UUID-LSD/Library/Caches", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/mobile/Containers/Data/InternalDaemon/UUID-501/Library/Caches", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/containers/Shared/SystemGroup/systemgroup.com.apple.lsd.iconscache/Library/Caches/com.apple.IconsCache", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/containers/Shared/SystemGroup/UUID-GRP/Library/Caches", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/mobile/Library/SpringBoard", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/mobile/Library/FrontBoard", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/db/lsd", var); mkpath(d);
		snprintf(d, sizeof(d), "%s/mobile/Library/Caches/com.apple.metal", var); mkpath(d);
	}
	write_text(photo, "PHOTO-KEEP");
	write_text(app, "APP-KEEP");
	write_text(lsd, "LSD-OLD");
	write_text(metal, "METAL-OLD");
	write_text(mob_cs, "CS-OLD-1");
	write_text(sys_cs, "CS-OLD-2");
	write_text(sys_keep, "KEEP-OTHER");
	write_text(id_cs, "CS-OLD-501");
	write_text(grp_icons, "ICON-OLD");
	write_text(grp_lsd, "LSDID-OLD");
	write_text(icon_state, "ICONSTATE-OLD");
	write_text(fb_db, "FBDB-OLD");
	write_text(sym_target, "OUTSIDE-MUST-SURVIVE");
	assert(symlink(sym_target, sym_link) == 0);
	write_text(plist, "<dict><key>ProductVersion</key><string>16.5</string>"
	                  "<key>ProductBuildVersion</key><string>20F66</string></dict>");

	/* 1. First boot initializes marker and preserves everything */
	rc = hakios_migrate_sys_caches(var, plist, apps, "kver-1", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 1 && cleared == 0);
	assert(exists(photo) && exists(app) && exists(lsd) && exists(metal) && exists(mob_cs) && exists(sys_cs) && exists(id_cs) && exists(grp_icons) && exists(grp_lsd) && exists(icon_state) && exists(fb_db));

	/* 2. Same version and same /Applications is a no-op */
	rc = hakios_migrate_sys_caches(var, plist, apps, "kver-1", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 0 && cleared == 0);
	assert(exists(lsd) && exists(id_cs) && exists(grp_icons) && exists(icon_state));

	/* 3. Same iOS version but removing Tips.app triggers full cache + InternalDaemon + SystemGroup + SpringBoard cleanup */
	assert(rmdir(app2) == 0);
	rc = hakios_migrate_sys_caches(var, plist, apps, "kver-1", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 2 && cleared == 9);
	assert(!exists(lsd) && !exists(metal) && !exists(mob_cs) && !exists(sys_cs) && !exists(id_cs) && !exists(grp_icons) && !exists(grp_lsd) && !exists(icon_state) && !exists(fb_db));
	assert(exists(photo) && exists(app) && exists(sys_keep) && exists(sym_target));

	/* 4. Version upgrade clears ONLY non-symlink allowlisted caches, preserves user data & symlink target */
	write_text(lsd, "LSD-NEW");
	write_text(sys_cs, "CS-NEW");
	write_text(plist, "<dict><key>ProductVersion</key><string>16.6</string>"
	                  "<key>ProductBuildVersion</key><string>20G75</string></dict>");
	rc = hakios_migrate_sys_caches(var, plist, apps, "kver-2", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 2 && cleared == 4);
	assert(!exists(lsd) && !exists(sys_cs));
	assert(exists(photo) && exists(app) && exists(sys_keep) && exists(sym_target));

	/* 5. Missing plist falls back to fallback_kver */
	write_text(lsd, "LSD-NEW2");
	rc = hakios_migrate_sys_caches(var, "/nonexistent/plist", apps, "kver-3", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 2 && cleared == 3);
	assert(!exists(lsd) && exists(photo) && exists(app));

	/* 6. Empty version fails closed (no-op) */
	rc = hakios_migrate_sys_caches(var, "/nonexistent/plist", apps, "", host_empty_tree, host_iter_dir, &cleared);
	assert(rc == 0 && cleared == 0);

	printf("U3 hakios.cache_migrate.h ASan/UBSan tests: 6/6 PASS\n");
	return 0;
}
'''


def main():
    with tempfile.TemporaryDirectory(prefix="u3-test-") as td:
        tmp = Path(td)
        src = tmp / "harness.c"
        exe = tmp / "harness"
        run_root = tmp / "root"
        run_root.mkdir()
        src.write_text(HARNESS_C, encoding="utf-8")
        subprocess.run(
            ["gcc", "-O1", "-g", "-Wall", "-Wextra", "-Werror",
             "-fsanitize=address,undefined", f"-I{HEADER_DIR}",
             str(src), "-o", str(exe)],
            check=True,
        )
        subprocess.run([str(exe), str(run_root)], check=True)


if __name__ == "__main__":
    main()
