"""Emergency stop must leave an audit record even when process inspection fails."""
import unittest
from unittest.mock import Mock

from supervisor import Supervisor


class StopAudit(unittest.TestCase):
    def test_poll_failure_is_recorded_and_retry_is_explicit(self):
        supervisor = Supervisor()
        supervisor.reset()
        worker = Mock()
        worker.poll.side_effect = OSError("status unavailable")
        supervisor.worker = worker

        with self.assertRaisesRegex(OSError, "status unavailable"):
            supervisor.emergency_stop()
        self.assertTrue(supervisor.latched)
        self.assertEqual([row["outcome"] for row in supervisor.audit], ["unconfirmed"])
        worker.terminate.assert_not_called()

        worker.poll.side_effect = None
        worker.poll.return_value = 0
        self.assertEqual(supervisor.emergency_stop()["outcome"], "already stopped")
        self.assertTrue(supervisor.latched)
