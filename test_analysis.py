"""Regression checks for the image boundary, matrix, plot and worked example."""

import unittest

import numpy as np

from analysis_view import pair, params, plane, product, rule, table
from geometry import image_frame, matrix


class AnalysisTests(unittest.TestCase):
    def test_odd_dimensions(self):
        np.testing.assert_array_equal(
            image_frame((7, 3)),
            [[-3.5, 3.5, 3.5, -3.5], [1.5, 1.5, -1.5, -1.5], [1, 1, 1, 1]],
        )

    def test_corners_and_graph(self):
        src = image_frame((40, 20))
        x, y = src[:2]
        for args, xy in [
            ((0, 90, 0), (-y, x)),
            ((1, 2, 0.5), (2 * x, y / 2)),
            ((2, 0, 0), (x, -y)),
            ((2, 1, 0), (-x, y)),
            ((2, 2, 0), (y, x)),
            ((2, 3, 0), (-y, -x)),
            ((2, 4, 0), (-x, -y)),
            ((3, -0.25, 0), (x - 0.25 * y, y)),
            ((3, 0, 2), (x, y + 2 * x)),
            ((4, 7, -3), (x + 7, y - 3)),
        ]:
            with self.subTest(args=args):
                M = matrix(*args)
                dest = M @ src
                np.testing.assert_allclose(
                    dest, np.vstack([*xy, np.ones(4)]), atol=1e-10
                )
                fig = plane(src, dest, 2)
                self.assertEqual(fig.layout.yaxis.scaleanchor, "x")
                self.assertEqual(fig.layout.yaxis.scaleratio, 1)
                for trace, points in zip(fig.data, [src, dest]):
                    np.testing.assert_array_equal(trace.x, points[0, [0, 1, 2, 3, 0]])
                    np.testing.assert_array_equal(trace.y, points[1, [0, 1, 2, 3, 0]])
                    self.assertGreater(trace.marker.size[2], trace.marker.size[0])
                self.assertEqual(table(src, dest, 2).count('class="picked"'), 1)
                self.assertTrue(params(*args))
                self.assertTrue(all(rule(*args)))
                for k in range(4):
                    self.assertIn(pair(dest[:, k]), table(src, dest, k))
                    self.assertIn("x′", product(M, src[:, k], dest[:, k]))

    def test_sample(self):
        src = image_frame((960, 720))
        dest = matrix(0, 30) @ src
        self.assertEqual(pair(dest[:, 0]), "(-595.692, 71.769)")
        self.assertEqual(pair(dest[:, 2]), "(595.692, -71.769)")

    def test_identity_scale(self):
        src = image_frame((101, 401))
        for args in [(0, 0), (1, 1, 1), (3, 0, 0), (4, 0, 0)]:
            np.testing.assert_array_equal(matrix(*args) @ src, src)


if __name__ == "__main__":
    unittest.main()
