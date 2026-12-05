#include "client_demo_machine.h"
#include <stdio.h>

typedef struct ClientPayload {
    unsigned int sample_number;
    double temperature;
} ClientPayload;

static int check(ESCX_ProcessStatus status, const char *operation)
{
    if (status == ESCX_STATUS_PROCESSED) return 1;
    (void)fprintf(stderr, "%s failed: %d\n", operation, (int)status);
    return 0;
}

int main(void)
{
    ESCX_StateMachine machine;
    client_demo_Storage storage;
    client_demo_Context context;
    ClientPayload payload;
    ESCX_Event event;
    int result = 1;

    context.user_context = (void*)0;
    context.machine = (ESCX_StateMachine*)0;
    context.external_function = (ESCX_ExternalFunctionCallback)0;
    context.condition = (client_demo_ConditionCallback)0;
    context.execute = (client_demo_ExecutableCallback)0;

    if (!check(client_demo_initialize(&machine, &storage, &context), "initialize")) return 1;
    if (!check(ESCX_StateMachineStart(&machine), "start")) goto cleanup;

    /* No payload: idle -> running. */
    if (!check(ESCX_StateMachineSend(&machine, CLIENT_DEMO_EVENT_START, (void*)0), "start event")) goto cleanup;

    /* With payload: data is a borrowed pointer, not a copied object. */
    payload.sample_number = 17U;
    payload.temperature = 23.5;
    if (!check(ESCX_StateMachineSend(&machine, CLIENT_DEMO_EVENT_SAMPLE, &payload), "sample event")) goto cleanup;

    /* Full event form, also with a payload. */
    event.name_id = CLIENT_DEMO_EVENT_SAMPLE;
    event.type = ESCX_EVENT_TYPE_EXTERNAL;
    event.origin_type = ESCX_EVENT_ORIGIN_PLATFORM;
    event.invoke_id = ESCX_NO_INVOKE;
    event.send_id = ESCX_NO_SEND_ID;
    event.data = &payload;
    if (!check(ESCX_StateMachineSendEvent(&machine, &event), "structured sample")) goto cleanup;

    if (!check(ESCX_StateMachineSend(&machine, CLIENT_DEMO_EVENT_STOP, (void*)0), "stop event")) goto cleanup;
    result = 0;
cleanup:
    ESCX_StateMachineStop(&machine);
    return result;
}
