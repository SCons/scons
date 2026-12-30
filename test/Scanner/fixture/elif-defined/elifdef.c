#define PRESENT 0
#if 0
#include "inactive.h"
#elifdef/* before
 comment */PRESENT
#include "active.h"
#else
#include "inactive.h"
#endif
