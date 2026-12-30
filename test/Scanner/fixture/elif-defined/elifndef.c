#if 0
#include "inactive.h"
#elifndef /* before
 comment */ ABSENT /* after */
#include "active.h"
#else
#include "inactive.h"
#endif
