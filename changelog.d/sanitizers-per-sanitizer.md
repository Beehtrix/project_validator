- **`ci-build-types` judges sanitizers per sanitizer, not per platform** (#679): every OS/compiler combination still
  builds Debug and Release (FAIL otherwise), and each sanitizer CI runs must run in a Debug and in a Release build
  somewhere (WARN otherwise), since optimization changes which bugs it sees. A job's sanitizers come from its flags
  and from the build files' options for its OS, compiler and `-D` definitions, no longer from a cmake_template-only
  pattern; a combination that could run a sanitizer CI runs elsewhere gets a note. Reports show each configuration's
  sanitizers ("Debug + ASan, UBSan").
