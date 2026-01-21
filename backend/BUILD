load("@rules_python//python:defs.bzl", "py_binary", "py_library")

py_library(
    name = "app_lib",
    srcs = glob(["app/**/*.py"]),
    deps = [],
    visibility = ["//visibility:public"],
)

py_binary(
    name = "server",
    srcs = ["app/main.py"],
    main = "app/main.py",
    deps = [":app_lib"],
)
