from pathlib import Path

def create_project(project_name, destination):
    root = Path(destination) / project_name

    directories = [
        "src",
        "src/app",
        "src/platform",
        "include",
        "libs",
        "libs/thirdparty",
        "resources",
        "tests",
        f"{project_name}.xcodeproj"
    ]

    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)

    files = {
        "src/main.c": """#include <stdio.h>
#include "app/app.h"

int main(void)
{
    app_init();
    return 0;
}
""",

        "src/app/app.h": """#ifndef APP_H
#define APP_H

void app_init(void);

#endif
""",

        "src/app/app.c": """#include <stdio.h>
#include "app.h"

void app_init(void)
{
    printf("Application Initialized\\n");
}
""",

        "include/common.h": """#ifndef COMMON_H
#define COMMON_H

#define VERSION "1.0"

#endif
""",

        "tests/test_main.c": """#include <assert.h>

int main(void)
{
    return 0;
}
""",

        f"{project_name}.xcodeproj/project.pbxproj":
        "// Xcode PBX project file"
    }

    for filename, content in files.items():
        (root / filename).write_text(content)

    return root
