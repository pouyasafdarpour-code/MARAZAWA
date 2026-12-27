---
name: profile-stage-compositing
description: Composite supplied human footage into a Marazawa social-profile wall, with avatar emergence, depth, contact shadows and interactive props.
---

# Profile stage

Build the physical profile wall at the source shot's coordinates. Match avatar center, floor horizon and interaction points before animating. Use an original Marazawa interface rather than leaving another account's text behind the performer.

Test foreground mattes at the opening portal, jump, reaching hand, widest pose and close-up. Background subtraction can leave printed letters and shadows attached to the body; inspect real frames before processing the entire clip. Prefer a human segmentation model when available and authorized. Tune edge choke and feather gently; inspect hair, fingers and dark fabric.

The opening circular portal is a deliberate mask, not a mistake. Transition from the portal to the full-body matte as the performer leaves the circle. Keep the profile logo underneath so the circle remains meaningful after the exit.

Preserve actual performance timing. Move graphic objects to the performer's touch point, not the reverse. Give a shelf or button a contact shadow and brief weight response. Separate subject, props, light strings and wall so their occlusion is physically coherent.

Use deterministic timelines. Avoid overlapping tweens on the same transform property. Render a short motion sample to detect matte flicker; screenshots alone cannot validate temporal edges.

Keep local models, environments and raw reference footage outside the Git commit. Record the model and exact dependency versions in the local production manifest.

When changing wardrobe, inspect turns and close-ups as a sequence. A photoreal costume reference is not evidence of a temporally coherent garment replacement. Pose-warped patches can create detached scarf edges, rigid folds or false occlusions. Label those outputs as experiments and report remaining defects; do not describe them as finished production wardrobe.
