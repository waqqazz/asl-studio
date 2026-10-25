import time


class LetterStabilizer:
    """
    Accepts a sign once after it has remained stable.

    A held sign cannot be accepted again until the user
    removes their hand or changes to a different sign.
    """

    def __init__(self, required_frames=8):
        self.required_frames = required_frames

        self.current_label = None
        self.frame_count = 0

        # The sign that has already been accepted.
        self.accepted_label = None

    def update(self, label, confidence=0.0):
        """
        Process one prediction.

        Returns:
            A newly accepted letter, or None.
        """

        # No valid sign.
        if not label or label in ("No hand", "Unknown"):

            # IMPORTANT:
            # Removing the hand resets the accepted sign.
            self.current_label = None
            self.frame_count = 0
            self.accepted_label = None

            return None

        # If the user is still holding the same sign
        # that we already accepted, do nothing.
        if label == self.accepted_label:
            return None

        # Same prediction as previous frame.
        if label == self.current_label:
            self.frame_count += 1

        else:
            # New candidate sign.
            self.current_label = label
            self.frame_count = 1

        # Wait until the prediction is stable.
        if self.frame_count < self.required_frames:
            return None

        # Accept the new sign.
        self.accepted_label = label

        return label

    def reset(self):
        self.current_label = None
        self.frame_count = 0
        self.accepted_label = None