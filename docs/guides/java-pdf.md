---
title: Convert HTML to PDF in Java, Kotlin and Spring Boot
description: Generate a PDF from HTML and CSS on Java 17+. Try a one-file invoice, add the Fullbleed JAR with Maven or Gradle and return a PDF from Spring Boot.
---

# Convert HTML to PDF in Java

Save [Invoice.java](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/Invoice.java)
and [fullbleed-0.1.0.jar](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/fullbleed-0.1.0.jar)
in the same directory. With a supported JDK 17 or newer, run one command there.

```sh
java --enable-native-access=ALL-UNNAMED -cp fullbleed-0.1.0.jar Invoice.java
```

Open `invoice.pdf` and `invoice.png`. Change `client` or the quantity of prints in
`Invoice.java` and run it again. The example calculates prices in cents, draws
the sunset in memory and embeds the artwork in the invoice. Each run replaces
both files.

[![Sundial Press invoice with a sunset illustration, four print charges and a total of $1,830.](https://fullbleed-engine.github.io/fullbleed-java/invoice.png)](https://fullbleed-engine.github.io/fullbleed-java/invoice.pdf){ target="_blank" }

[View the invoice PDF](https://fullbleed-engine.github.io/fullbleed-java/invoice.pdf) ·
[Download all three projects](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/fullbleed-examples.zip) ·
[SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/SHA256SUMS)

## Add Fullbleed to an application

Fullbleed hosts the Maven repository. Version `0.1.0` bundles the Fullbleed
`2.5.66` engine and fonts. The Java API has no additional Java dependencies.
After installation, rendering works offline.

=== "Maven"

    Add the repository and dependency inside your project's `pom.xml`. If those
    sections already exist, add just the child elements.

    ```xml
    <repositories>
      <repository>
        <id>fullbleed</id>
        <url>https://fullbleed-engine.github.io/fullbleed-java/maven/</url>
      </repository>
    </repositories>
    <dependencies>
      <dependency>
        <groupId>dev.fullbleed</groupId>
        <artifactId>fullbleed</artifactId>
        <version>0.1.0</version>
      </dependency>
    </dependencies>
    ```

=== "Gradle Kotlin DSL"

    In `build.gradle.kts`, add the repository and dependency.

    ```kotlin
    repositories {
        mavenCentral()
        maven("https://fullbleed-engine.github.io/fullbleed-java/maven/") {
            content { includeModule("dev.fullbleed", "fullbleed") }
        }
    }
    dependencies {
        implementation("dev.fullbleed:fullbleed:0.1.0")
    }
    ```

The JAR includes native libraries for Windows x64, Linux x64 and Arm64
(glibc), and macOS on Intel and Apple silicon. Use the architecture of
your JVM. Windows writes a verified copy under `~/.cache/fullbleed/java`.
Linux and macOS need a writable temporary directory that permits native
library loading. For a classpath application pass
`--enable-native-access=ALL-UNNAMED` to `java`. See
[OpenJDK's native access guidance](https://openjdk.org/jeps/472).

## Render a PDF and preview the pages

For a one-off PDF use `Fullbleed.pdf(html, css)`. To reuse a stylesheet,
a logo or metadata, build one renderer and pass it each document's HTML.

=== "Java"

    ```java
    import dev.fullbleed.Fullbleed;
    import java.nio.file.Files;
    import java.nio.file.Path;

    class Order {
        public static void main(String[] args) throws Exception {
            String name = "Ash & Alder Books";
            String html = "<h1>" + Fullbleed.escape(name) + "</h1><p>Order 2048</p>";
            var print = Fullbleed.builder()
                .title("Order 2048").language("en-US")
                .css("@page { size: A5; margin: 12mm } h1 { color: #176258 }")
                .build();
            Files.write(Path.of("order.pdf"), print.render(html));
            Files.write(Path.of("cover.png"), print.preview(html, 120).get(0));
        }
    }
    ```

=== "Kotlin"

    ```kotlin
    import dev.fullbleed.Fullbleed
    import java.nio.file.Files
    import java.nio.file.Path

    fun main() {
        val name = "Ash & Alder Books"
        val html = "<h1>${Fullbleed.escape(name)}</h1><p>Order 2048</p>"
        val print = Fullbleed.builder()
            .title("Order 2048").language("en-US")
            .css("@page { size: A5; margin: 12mm } h1 { color: #176258 }")
            .build()
        Files.write(Path.of("order.pdf"), print.render(html))
        Files.write(Path.of("cover.png"), print.preview(html, 120).first())
    }
    ```

    For a complete [Gradle project](https://github.com/fullbleed-engine/fullbleed-java/tree/v0.1.0/examples/kotlin),
    run `gradle run` in the `kotlin` directory of the examples ZIP and open
    [pass.pdf](https://fullbleed-engine.github.io/fullbleed-java/pass.pdf).

Each `render` or `preview` call runs a separate layout. `preview` returns one
PNG per page in order at 36–300 DPI. Use the PNGs to review layout and
inspect the PDF for final output. Both calls keep the entire result in memory.

To embed your own artwork, add `.image("logo.png", pngBytes)` before `.build()`
and use `<img src="logo.png" alt="Company name">`. Register a font with
`.font("Brand.ttf", fontBytes)`, then use its internal family name in CSS.
The included families are Inter, DM Serif Display and Bebas Neue.

## Download a PDF from Spring Boot

Unzip the [examples](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/fullbleed-examples.zip),
open the `spring-boot` directory and run these commands with Maven and a JDK.

```sh
mvn package
java --enable-native-access=ALL-UNNAMED -jar target/receipt-1.0.0.jar
```

Open `http://127.0.0.1:8080/receipt.pdf?name=Avery%20Chen`.
The [controller](https://github.com/fullbleed-engine/fullbleed-java/blob/v0.1.0/examples/spring-boot/src/main/java/demo/ReceiptApplication.java)
takes a short name, escapes it for a text node and returns the PDF with a
download filename and `Cache-Control: no-store`. Stop the demo with Ctrl+C.

Use trusted templates and assets. Keep arbitrary HTML, CSS, file paths and
URLs out of request parameters. An image path can match a bundled filename.
Unregistered external image reads raise `PdfException`. Limit concurrent
renders and document sizes in a server. The API is synchronous and each
call creates a separate engine.

[API reference](https://fullbleed-engine.github.io/fullbleed-java/api/) ·
[CSS support](../css-coverage.md) ·
[Source and tests](https://github.com/fullbleed-engine/fullbleed-java)
