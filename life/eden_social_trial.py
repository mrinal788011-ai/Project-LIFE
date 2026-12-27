"""Finite two-cell EDEN testimony trial. Run directly for an offline HTML replay."""
import argparse
from dataclasses import asdict, dataclass
import html
import json
import random


@dataclass(frozen=True)
class Claim:
    sender: str
    cell: int
    kind: str
    tick: int
    confidence: float = 1.0
    provenance: str = "direct"


def trial(seed, mode, rounds=32, *, message_cost=0, training_seed=None, receive=None, training_ticks=16, training_receive=None, practice_ticks=0, retained_training_ticks=None, inverted_ticks=(), counterbalance_training=False):
    return list(_trial_events(seed, mode, rounds, message_cost=message_cost,
                              training_seed=training_seed, receive=receive, training_ticks=training_ticks,
                              training_receive=training_receive, practice_ticks=practice_ticks,
                              retained_training_ticks=retained_training_ticks, inverted_ticks=inverted_ticks,
                              counterbalance_training=counterbalance_training))


def _trial_events(seed, mode, rounds=32, *, message_cost=0, training_seed=None, receive=None, training_ticks=16, training_receive=None, practice_ticks=0, retained_training_ticks=None, inverted_ticks=(), counterbalance_training=False):
    """Score a successful choice at 100 points and charge each sent message once."""
    if not isinstance(inverted_ticks, (tuple, set, frozenset)) or len(inverted_ticks) > 64 or any(
            type(t) is not int or not 0 <= t < rounds for t in inverted_ticks):
        raise ValueError("inverted_ticks must contain only ticks within the trial")
    if type(training_ticks) is not int or training_ticks not in (16, 32, 64):
        raise ValueError("training_ticks must be 16, 32 or 64")
    if type(message_cost) is not int or not 0 <= message_cost <= 100:
        raise ValueError("message_cost must be an integer from 0 through 100")
    if mode not in ("silent", "honest", "shuffled", "resource-only", "cost-aware", "feedback-stop", "feedback-retry", "learned") or not 1 <= rounds <= 64:
        raise ValueError("invalid trial bounds")
    if type(practice_ticks) is not int or practice_ticks not in (0, 4, 8, 16, 32):
        raise ValueError("practice_ticks must be 0, 4, 8, 16 or 32")
    if practice_ticks and (training_seed is None or practice_ticks >= rounds):
        raise ValueError("post-transfer practice requires training and subsequent evaluation")
    if retained_training_ticks is not None:
        if type(retained_training_ticks) is not int or retained_training_ticks not in range(0, training_ticks + 1, 4):
            raise ValueError("retained training ticks must be whole four-tick blocks within training")
        if not practice_ticks:
            raise ValueError("partial training history requires post-transfer practice")
    world, adam, eve, noise = (random.Random(seed * 4 + i) for i in range(4))
    policies = {"Adam": adam, "Eve": eve}
    resources = [world.randrange(2) for _ in range(rounds)]
    shuffled = ["resource" if i % 2 == target else "hazard" for i, target in enumerate(resources)]
    noise.shuffle(shuffled)
    beliefs = {"Adam": {}, "Eve": {}}
    # Each four-tick block samples both actions once per sender.
    totals = {name: [0, 0] for name in policies}
    if training_receive is not None and training_seed is None:
        raise ValueError("a separate training receiver requires a training seed")
    if training_seed is not None:
        if mode != "learned" or min(training_seed, seed) < 0 or training_seed == seed:
            raise ValueError("transfer requires learned mode and distinct nonnegative seeds")
        training = trial(training_seed, "learned", training_ticks, message_cost=message_cost,
                         receive=receive if training_receive is None else training_receive,
                         training_ticks=training_ticks, counterbalance_training=counterbalance_training)
        if retained_training_ticks is not None:
            training = training[training_ticks - retained_training_ticks:]
        for event in training:
            sender = "Adam" if event["receiver"] == "Eve" else "Eve"
            totals[sender][int(event["sent"] is not None)] += event["net_points"]
    next_retry = dict.fromkeys(policies, 0)
    retry_used = dict.fromkeys(policies, False)
    failed_messages = dict.fromkeys(policies, 0)
    for tick in range(rounds):
        sender, receiver = ("Adam", "Eve") if tick % 2 == 0 else ("Eve", "Adam")
        cell = tick % 2
        resource = resources[tick]
        kind = "resource" if cell == resource else "hazard"
        beliefs[sender][cell] = (kind, "direct", tick)
        fallback = policies[receiver].randrange(2)
        sent = None
        claim = None
        destination = fallback
        phase = "scripted"
        send = mode in ("honest", "shuffled") or (mode == "resource-only" and kind == "resource")
        if mode == "cost-aware":
            # Honest delivery gains 50 expected points over a uniform fallback.
            send = message_cost < 50
        if mode in ("feedback-stop", "feedback-retry"):
            send = message_cost < 50 and failed_messages[sender] < 2
            if mode == "feedback-retry" and message_cost < 50 and failed_messages[sender] >= 2:
                if not retry_used[sender] and tick >= next_retry[sender]:
                    send = True
                    retry_used[sender] = True
        prior_rewards = None
        if mode == "learned":
            phase = "training" if training_seed is None and tick < training_ticks else "evaluation"
            if tick < practice_ticks:
                phase = "practice"
            silent_score, send_score = totals[sender]
            prior_rewards = {"silent": silent_score, "send": send_score}
            if phase in ("training", "practice"):
                send = bool((tick // 2) % 2)
                if phase == "training" and counterbalance_training and (tick // 4) % 2:
                    send = not send
            else:
                send = send_score > silent_score
        if send:
            reported = shuffled[tick] if mode == "shuffled" else kind
            sent = Claim(sender, cell, kind, tick)
            claim = Claim(sender, cell, reported, tick, provenance="testimony")
            beliefs[receiver][cell] = (reported, "testimony", tick)
            if receive is None:
                destination = cell if reported == "resource" else 1 - cell
            else:
                destination = receive(cell, reported)
                if type(destination) is not int or destination not in (0, 1):
                    raise ValueError("receiver returned an invalid cell")
            if tick in inverted_ticks:
                destination = 1 - destination
        success = destination == resource
        if mode in ("feedback-stop", "feedback-retry") and send:
            failed_messages[sender] = 0 if success else failed_messages[sender] + 1
            if failed_messages[sender] == 2:
                # Alternating senders: skip four personal turns before one retry.
                next_retry[sender] = tick + 10
        observed = "resource" if success else "hazard"
        prior_belief = beliefs[receiver].get(destination)
        beliefs[receiver][destination] = (observed, "direct", tick)
        belief_update = {"cell": destination, "before": prior_belief,
                         "after": beliefs[receiver][destination]}
        cost = message_cost if sent else 0
        net_points = 100 * int(success) - cost
        if phase in ("training", "practice"):
            totals[sender][int(send)] += net_points
        yield dict(sender=sender, prior_rewards=prior_rewards, training_seed=training_seed, world_seed=seed, phase=phase, mode=mode, tick=tick, receiver=receiver, sent=asdict(sent) if sent else None,
                           claim=asdict(claim) if claim else None,
                           action=destination, observed=observed, success=success, belief_update=belief_update,
                           message_cost=cost, net_points=net_points,
                           verified=observed == claim.kind if claim and destination == cell else None)


def replay(events):
    rows = []
    for event in events:
        update = event.get("belief_update") or {}
        fields = [event.get("world_seed", "unrecorded"), event.get("training_seed"), event.get("phase", "unrecorded"), event.get("mode", "unrecorded"), event["tick"], event.get("sender", "unrecorded"),
                  event.get("prior_rewards", "unrecorded"), event["receiver"], event.get("sent", "unrecorded"),
                  event["claim"], event["action"], event["observed"], event["verified"],
                  update.get("before", "unrecorded"), update.get("after", "unrecorded"),
                  event.get("message_cost", "unrecorded"), event.get("net_points", "unrecorded")]
        rows.append("<tr>" + "".join("<td>" + html.escape(json.dumps(v)) + "</td>" for v in fields) + "</tr>")
    return ("<!doctype html><meta charset=utf-8><title>EDEN social replay</title>"
            "<h1>EDEN social replay</h1><p>Finite two-cell trial · recorded events</p><table>"
            "<tr><th>World seed<th>Separate training seed<th>Decision phase<th>Channel policy<th>Tick<th>Sender<th>Prior total rewards<th>Receiver<th>Sent claim<th>Delivered claim<th>Destination<th>Direct observation<th>Claim verified<th>Receiver belief before observation<th>Receiver belief after observation<th>Message cost<th>Net points"
            + "".join(rows) + "</table>")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--mode", choices=("silent", "honest", "shuffled", "resource-only", "cost-aware", "feedback-stop", "feedback-retry", "learned"), default="honest")
    parser.add_argument("--message-cost", type=int, choices=range(101), metavar="0..100",
                        default=0, help="points charged per message (success earns 100)")
    parser.add_argument("--training-seed", type=int, help="train learned senders in a separate world")
    parser.add_argument("--training-ticks", type=int, choices=(16, 32, 64), default=16)
    parser.add_argument("--counterbalance-training", action="store_true",
                        help="alternate practice order between four-tick training blocks")
    parser.add_argument("--format", choices=("html", "json"), default="html")
    parser.add_argument("--invert-ticks", type=int, nargs="+", choices=range(32), metavar="0..31",
                        help="invert delivered message interpretation on these world ticks")
    args = parser.parse_args()
    if args.counterbalance_training and args.mode != "learned":
        parser.error("--counterbalance-training requires --mode learned")
    events = trial(args.seed, args.mode, message_cost=args.message_cost, training_seed=args.training_seed,
                   training_ticks=args.training_ticks, counterbalance_training=args.counterbalance_training,
                   inverted_ticks=tuple(args.invert_ticks or ()))
    print(json.dumps({"schema": "eden.social.v1", "events": events}) if args.format == "json" else replay(events))
