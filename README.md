# blood-kin

The look that Oxblood and Ukemi share, for macOS apps written in Blood.

![Every piece, in both apps' colors](docs/pieces.png)

- **Pieces:** buttons, symbol buttons, tabs, segments, switches, chips, tick boxes, settings, and the label of a button.
- **Styles:** the page, cards, dialogs, rows and fields, for what an app draws itself.
- **Diffs:** the ribbons between two columns, the map of the file, and the counts.
- **Icons:** [Pierre's](https://github.com/pierrecomputer/vscode-icons) for files.

Shapes and sizes are here, so they're the same in every app. Colors are the app's: it makes a `kin.Theme` for a dark
window and one for a light one, and gives it to each piece.

A piece belongs here once both apps have it. What only one of them has stays in that app.

Toasts are a package of their own, [`toast`](toast/README.md), which doesn't need `kin`. Their colors come from the app
too.

It works with Blood 0.0.30, on Apple silicon and macOS 15 or later.

## In an app

Add it to `package.blood`, and run `blood pkg lock`:

```blood
Dep { name: "kin", source: .Git { url: "https://github.com/eliottwantz/blood-kin.git", tag: "v0.2.2", path: "kin" }, allow_ffi: true }
```

Then make a theme and draw with it. [The demo](demo/src/main.blood) has one for each app, and every piece:

```blood
kin.button(mut v, "merge", "Merge", kin.Button { tone: .Strong }, theme, .Merge)
```

## Working on it

`mise run demo` opens a window with every piece, and `mise run demo:toasts` one with every kind of toast.
`mise run shots` draws them to `build/shots`, and `mise run check` and `mise run test` check it all.

Both packages have the version of the tag.

[MIT](LICENSE). The file icons have [their own license](assets/pierre-icons/LICENSE.md).
