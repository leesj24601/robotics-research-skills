"""Check the tensor shapes and self-attention connections shown in the diagram."""
import unittest
import importlib.util

try:
    import torch
except ImportError:  # optional: only the example model and this test need PyTorch
    torch = None


@unittest.skipIf(torch is None, "PyTorch is not installed (optional dependency)")
class DiagramModelTest(unittest.TestCase):
    def test_shapes_and_self_attention_sources(self):
        self.assertIsNotNone(importlib.util.find_spec("cnn_attention_classifier"),
                             "The public example model must exist.")
        from cnn_attention_classifier import CNNAttentionClassifier

        torch.set_num_threads(1)
        model = CNNAttentionClassifier().cpu().eval()
        shapes = {}
        handles = []
        for name in ("stage1", "stage2", "stage3", "classifier"):
            def record(module, inputs, output, name=name):
                shapes[name] = tuple(output.shape)
            handles.append(getattr(model, name).register_forward_hook(record))

        def check_sources(module, inputs):
            query, key, value = inputs
            self.assertIs(query, key)
            self.assertIs(key, value)
            shapes["tokens"] = tuple(query.shape)

        handles.append(model.attention.register_forward_pre_hook(check_sources))
        tensors = {}

        def record_attention(module, inputs, output):
            tensors["attended"] = output[0]

        def record_pooling(module, inputs):
            tensors["pooled"] = inputs[0]

        handles.append(model.attention.register_forward_hook(record_attention))
        handles.append(model.classifier.register_forward_pre_hook(record_pooling))
        try:
            for batch in (1, 2):
                with torch.no_grad():
                    logits = model(torch.randn(batch, 3, 32, 32, device="cpu"))
                self.assertEqual(shapes["stage1"], (batch, 16, 16, 16))
                self.assertEqual(shapes["stage2"], (batch, 32, 8, 8))
                self.assertEqual(shapes["stage3"], (batch, 64, 8, 8))
                self.assertEqual(shapes["tokens"], (batch, 64, 64))
                self.assertEqual(tuple(logits.shape), (batch, 10))
                self.assertTrue(torch.isfinite(logits).all())
                torch.testing.assert_close(tensors["pooled"],
                                           tensors["attended"].sum(dim=1) / 64)
            self.assertEqual(model.attention.num_heads, 4)
            self.assertEqual(model.attention.head_dim, 16)
            self.assertEqual(tuple(model.attention.in_proj_weight.shape), (192, 64))
            self.assertEqual(model.classifier[0].in_features, 64)
            self.assertEqual(model.classifier[0].out_features, 32)
        finally:
            for handle in handles:
                handle.remove()


if __name__ == "__main__":
    unittest.main()
