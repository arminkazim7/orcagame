# Octopus and sea-spirit art

`octopus-spirit-companions.svg` is a transparent-background, scalable vector illustration for the underwater game. It depicts the orange octopus with four friendly glowing sea spirits, bubbles and soft highlights.

## Use in the browser

The SVG can be used directly as an image:

```html
<img src="../src/assets/octopus-spirit-companions.svg" alt="Octopus surrounded by friendly sea spirits">
```

Or load it into the HTML5 Canvas renderer with an `Image` and draw it with `ctx.drawImage(image, x, y, width, height)` after the image has loaded.

## Art constraints

All character silhouettes are built from smooth Bézier curves, ellipses and circles. There are no polygonal character meshes or sharp geometric outlines. The SVG is self-contained and has no external font, image or runtime dependency.
