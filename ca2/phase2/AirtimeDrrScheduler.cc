#include "AirtimeDrrScheduler.h"

namespace ca2 {

Define_Module(AirtimeDrrScheduler);

void AirtimeDrrScheduler::initialize(int stage)
{
    AirtimeSchedulerBase::initialize(stage);
    if (stage == INITSTAGE_LOCAL) {
        quantum = par("quantum");
        deficit.assign(getNumQueues(), SIMTIME_ZERO);
        WATCH_VECTOR(deficit);
    }
}

// Called once each time the MAC takes a frame. Return the index of the queue
// to serve, or -1 if every queue is empty. Available helpers (see
// AirtimeSchedulerBase.h): getNumQueues(), hasPacket(i), headAirtime(i).
//
// Airtime deficit round robin. deficit[i] is the airtime (data PPDU time)
// queue i may still use in the current round. The pointer `current` stays on a
// queue while it has positive credit, so a queue keeps sending until its
// credit runs out; then it gets a fresh quantum and the turn passes on.
//  (a) never -1 while some queue holds a frame: the loop only ends by returning
//      a non-empty queue, and it terminates because every visit to a non-empty
//      queue with no credit adds quantum > 0, so credit eventually turns positive;
//  (b) each backlogged queue gets one quantum per round and pays headAirtime per
//      frame, so in the long run all backlogged stations get equal airtime;
//  (c) an empty queue's deficit is reset to 0, so idle stations save no credit;
//  (d) credit is added in quantum steps, once per visit of the round robin.
int AirtimeDrrScheduler::schedulePacket()
{
    int n = getNumQueues();
    bool any = false;
    for (int i = 0; i < n && !any; i++)
        any = hasPacket(i);
    if (!any)
        return -1;

    while (true) {
        if (!hasPacket(current)) {
            deficit[current] = SIMTIME_ZERO;
            current = (current + 1) % n;
        }
        else if (deficit[current] <= SIMTIME_ZERO) {
            deficit[current] += quantum;
            current = (current + 1) % n;
        }
        else {
            deficit[current] -= headAirtime(current);
            return current;
        }
    }
}

} // namespace ca2
