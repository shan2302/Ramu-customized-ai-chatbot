# Study knowledge base

## Artificial intelligence
**Definition:** Artificial intelligence (AI) is the field of building computer systems that perform tasks associated with abilities such as perception, language, reasoning, or decision-making.
**Simple explanation:** AI describes a broad goal; systems may use rules, learned patterns, or a combination.
**Example:** A program that classifies an image as containing a cat uses an AI technique.

## Machine learning
**Definition:** Machine learning (ML) is a family of methods that fit patterns from data to make predictions or decisions.
**Simple explanation:** Instead of writing every decision as a rule, developers provide examples and a learning algorithm adjusts a model.
**Example:** A spam filter learns from labeled spam and non-spam messages.

## Deep learning
**Definition:** Deep learning uses neural networks with multiple computational layers to learn representations from data.
**Simple explanation:** Layered transformations can build complex patterns from simpler ones, often with substantial training data and compute.
**Example:** A vision model can learn edges, shapes, and object patterns across layers.

## Neural networks
**Definition:** A neural network is a parameterized function made of connected units arranged in layers.
**Simple explanation:** Each layer transforms input values; training adjusts parameters to reduce a chosen error measure.
**Example:** A small network can use measured flower features to predict a flower category.

## Large language models
**Definition:** A large language model (LLM) is a model trained to predict and generate sequences of text tokens from context.
**Simple explanation:** It learns statistical language patterns and can perform varied text tasks, but may produce plausible-sounding errors.
**Example:** Given a question and context, an LLM can draft an explanation.

## Tokens
**Definition:** Tokens are the text units a language model processes; they may be whole words, word pieces, punctuation, or other units.
**Simple explanation:** Tokenization is not the same as counting words or characters.
**Example:** A long or uncommon word may be represented by multiple tokens.

## Context windows
**Definition:** A context window is the bounded amount of tokenized input and generated output a model can handle in one request.
**Simple explanation:** The prompt, conversation history, and answer all use part of this capacity.
**Example:** An application may send only recent chat messages to keep a request within the model's context limit.

## Temperature
**Definition:** Temperature is a generation setting that changes how probability differences influence token selection.
**Simple explanation:** Lower values tend to make outputs more predictable; higher values can increase variation. It does not measure correctness.
**Example:** A lower temperature may suit a consistent definition, while a higher value may produce more varied brainstorming.

## Structured output
**Definition:** Structured output constrains a model response to a format such as JSON that follows a specified shape.
**Simple explanation:** A schema makes responses easier for software to parse, though the application should still validate them.
**Example:** An MCQ generator can return questions with options, an answer, and an explanation as JSON fields.

## Prompt engineering
**Definition:** Prompt engineering is the practice of writing instructions and context to guide a model toward a useful response.
**Simple explanation:** Clear roles, tasks, constraints, examples, and relevant context can improve response consistency.
**Example:** Asking for a beginner definition, one analogy, and a short example is more specific than asking “explain this.”

## Training versus inference
**Definition:** Training adjusts model parameters using data and an optimization procedure; inference uses the resulting parameters to generate an output.
**Simple explanation:** Learning is performed during training. Ordinary prompting uses the trained model without updating its parameters.
**Example:** Fitting a classifier on labeled examples is training; classifying a new example is inference.

## Supervised learning
**Definition:** Supervised learning trains from examples paired with target labels or values.
**Simple explanation:** The model learns a mapping from inputs to known answers.
**Example:** Training on emails labeled “spam” or “not spam” is a classification task.

## Unsupervised learning
**Definition:** Unsupervised learning looks for structure in data without supplied target labels.
**Simple explanation:** It can group or represent examples based on patterns in their features.
**Example:** Clustering can group customers with similar recorded behaviour, without predefined group labels.

## Programming fundamentals
**Definition:** A program is a set of instructions expressed in a language that a computer can execute or interpret.
**Simple explanation:** Programs combine values, variables, control flow, and functions to perform tasks.
**Example:** A loop can repeat an operation for every item in a list.

## Java programming language
**Definition:** Java is a general-purpose, class-based programming language. Java source code is commonly compiled to bytecode that runs on a Java Virtual Machine (JVM).
**Simple explanation:** The JVM provides a runtime layer between compiled Java bytecode and the operating system, which helps the same bytecode run on different systems with compatible JVMs.
**Example:** A Java program can define a `Main` class with a `main` method as an entry point, then compile and run that class with the Java development tools.

## APIs and HTTP
**Definition:** An application programming interface (API) is a defined way for software components to request services or exchange data. HTTP is a common request-response protocol for web APIs.
**Simple explanation:** A client sends a request to an endpoint; a server processes it and returns a response, often encoded as JSON.
**Example:** A browser can send a POST request containing a study question to a backend endpoint.

## Algorithms and complexity
**Definition:** An algorithm is a finite, well-defined sequence of steps for solving a problem. Complexity analysis estimates how an algorithm's resource use grows with input size.
**Simple explanation:** Big O notation describes an upper-bound growth rate, such as O(1), O(log n), O(n), O(n log n), or O(n²); it does not directly state elapsed seconds.
**Example:** Binary search on a sorted array takes O(log n) comparisons, while scanning each item takes O(n).

## A* search algorithm (A-star)
**Definition:** A* is an informed graph-search algorithm that chooses which path to explore using `f(n) = g(n) + h(n)`. Here `g(n)` is the cost already paid from the start to node `n`, and `h(n)` estimates the remaining cost from `n` to the goal.
**Simple explanation:** A* balances progress so far with a guess of what remains. It repeatedly expands the reachable node with the lowest `f` value, updates its neighbors, and stops when the goal is selected. With a suitable admissible heuristic (one that never overestimates the true remaining cost), it finds a least-cost path under the standard graph-search assumptions.
**Example:** Suppose the route through A costs 6 in total, while the route through B costs 5. If their estimates correctly indicate those totals, A* explores the lower estimated total first and returns the cheaper route.
**Diagram request:** Show a small labelled graph, and explain `g`, `h`, and `f` beside it. Use a plain-text diagram in a fenced code block because the chat does not render Mermaid diagrams.

## Data structures and abstract data types
**Definition:** A data structure organizes data to support particular operations. An abstract data type specifies the operations and behavior without requiring one implementation.
**Simple explanation:** Arrays provide indexed access; linked lists connect nodes; stacks are last-in-first-out; queues are first-in-first-out; trees represent hierarchies; graphs represent relationships; hash tables map keys to values.
**Example:** A queue is useful for processing print jobs in arrival order. A hash table can retrieve a value by key with expected constant-time lookup under suitable assumptions.

## Operating systems
**Definition:** An operating system manages computer hardware and provides services and abstractions used by applications.
**Simple explanation:** The OS schedules processes and threads, manages memory and files, controls devices, and offers system calls. Virtual memory gives processes a managed address space and uses paging to move memory pages between RAM and storage.
**Example:** A scheduler shares CPU time among runnable processes; a file system stores named files and directories on storage.

## Processes, threads, and synchronization
**Definition:** A process is a running program with its own execution state and resources; a thread is an execution path within a process.
**Simple explanation:** Threads in one process can share memory, so concurrent access to shared data must be coordinated. Locks, mutexes, and semaphores can protect critical sections. A deadlock can occur when processes wait indefinitely for resources held by one another.
**Example:** A mutex can ensure that only one thread updates a shared counter at a time.

## Database systems and SQL
**Definition:** A database management system (DBMS) stores and retrieves data while providing controlled access, integrity, and transaction services. SQL is a language commonly used with relational databases.
**Simple explanation:** Relational databases organize data into tables with rows and columns. Keys connect tables, and queries select or update records. Normalization helps reduce duplicated data and update anomalies.
**Example:** A SELECT query can retrieve students whose semester is 6; a foreign key can connect each course enrollment to a student record.

## Database transactions and ACID
**Definition:** A transaction is a logical unit of database work. ACID describes atomicity, consistency, isolation, and durability properties used to reason about reliable transactions.
**Simple explanation:** A transaction should complete fully or be rolled back, preserve database rules, avoid unsafe interference with concurrent work, and remain committed after a failure according to the system's guarantees.
**Example:** Transferring money between two accounts should debit one account and credit the other as a single transaction.

## Computer networks and protocol layers
**Definition:** A computer network connects devices so they can exchange data using protocols. Layered models divide communication tasks into related responsibilities.
**Simple explanation:** The TCP/IP suite includes link, internet, transport, and application functions. IP addresses and forwards packets; transport protocols such as TCP and UDP provide different end-to-end services.
**Example:** A browser uses DNS to look up a server address, then commonly uses HTTP over TCP or another supported transport to request a page.

## Web development and REST APIs
**Definition:** Web applications combine client-side interfaces with server-side logic and data services. A REST-style API commonly exposes resources through HTTP methods and URLs.
**Simple explanation:** HTML structures a page, CSS styles it, and JavaScript adds interactive behavior. A frontend can call a backend endpoint, which validates input and returns a response such as JSON.
**Example:** A study app can send a POST request with a question and receive a JSON response containing the tutor's answer.

## Software engineering and the software lifecycle
**Definition:** Software engineering applies systematic methods to specify, design, build, test, deploy, and maintain software.
**Simple explanation:** A lifecycle may include requirements, design, implementation, testing, release, and maintenance. Agile methods organize work into short feedback cycles; requirements describe expected behavior and constraints.
**Example:** Acceptance criteria can define when a feature is complete, while automated regression tests check that later changes do not break existing behavior.

## Software testing
**Definition:** Software testing evaluates software behavior and looks for defects or mismatches with requirements.
**Simple explanation:** Unit tests check small components; integration tests check interactions; system tests cover an assembled system; acceptance tests check user or business requirements. Tests reduce risk but cannot prove the absence of every defect.
**Example:** A unit test can check that a sorting function returns items in ascending order for empty, single-item, and multi-item inputs.

## Compiler phases
**Definition:** A compiler translates a program from a source language into another representation, often machine code or bytecode.
**Simple explanation:** Common phases include lexical analysis, parsing, semantic analysis, intermediate representation, optimization, and code generation. Symbol tables record information such as declared identifiers and types.
**Example:** A parser checks whether tokens form a valid expression according to a grammar; code generation then emits instructions for a target machine.

## Automata, grammars, and computability
**Definition:** Automata theory studies abstract machines and the languages they recognize; computability theory studies which problems can be solved by algorithms.
**Simple explanation:** Finite automata recognize regular languages, pushdown automata model stack-based recognition of context-free languages, and Turing machines provide a general model of computation. A problem is undecidable if no algorithm solves every instance.
**Example:** A regular expression can describe a regular language, while a context-free grammar can describe nested structures such as balanced parentheses.

## Object-oriented programming
**Definition:** Object-oriented programming organizes software around objects that combine state and behavior, often using classes as blueprints.
**Simple explanation:** Encapsulation groups data with operations; inheritance can reuse or extend behavior; polymorphism lets different types respond through a shared interface; abstraction exposes essential behavior while hiding details.
**Example:** A `Shape` interface can define an `area` operation implemented differently by `Circle` and `Rectangle` classes.

## Version control and Git
**Definition:** Version control records changes to files so developers can inspect history and collaborate.
**Simple explanation:** Git stores snapshots and supports branches for parallel work. A commit records a change; merging combines histories; a conflict needs human or tool-guided resolution when edits overlap.
**Example:** A developer can create a feature branch, commit changes, and merge it after review.

## DevOps and CI/CD
**Definition:** DevOps combines development and operations practices to deliver and operate software reliably. CI/CD automates integration, testing, and delivery or deployment steps.
**Simple explanation:** A pipeline can build an application, run tests, package outputs, and deploy them. Configuration management tools help apply repeatable server settings.
**Example:** A Git push can trigger a pipeline that runs tests and deploys a successful build to a staging environment.

## Cloud computing and virtualization
**Definition:** Cloud computing provides configurable computing resources over a network. Virtualization creates isolated virtual machines or environments on shared physical infrastructure.
**Simple explanation:** IaaS offers virtualized infrastructure, PaaS provides a managed application platform, and SaaS provides a complete hosted application. Containers package applications with dependencies while sharing the host operating-system kernel.
**Example:** A team can deploy a web service to a cloud platform and scale its instances as demand changes.

## Distributed systems
**Definition:** A distributed system consists of independent computers that communicate and coordinate to provide a service.
**Simple explanation:** Distributed systems must handle network delay, partial failure, concurrent updates, and data replication. Clock synchronization and consensus protocols help coordinate events or decisions, but their guarantees depend on system assumptions.
**Example:** A replicated database may keep copies of records on several machines so the service can continue through some failures.

## Cybersecurity fundamentals
**Definition:** Cybersecurity protects systems, networks, and data against unauthorized access, disruption, or alteration.
**Simple explanation:** The CIA triad refers to confidentiality, integrity, and availability. Authentication verifies identity; authorization determines permitted actions. Encryption protects confidentiality, while cryptographic hashes can detect data changes but do not encrypt data.
**Example:** A secure login verifies a user's identity, then checks whether that user is authorized to view a particular record.

## Computer architecture
**Definition:** Computer architecture describes the organization and behavior of a computer system as visible to software, including its instruction set and major hardware components.
**Simple explanation:** A CPU executes instructions, registers hold small fast values, caches reduce average memory access time, and RAM stores active program data. A GPU is designed for highly parallel workloads.
**Example:** A program's compiled instructions are loaded into memory and executed by the CPU, which reads and writes data through the memory hierarchy.

## Computer vision and image processing
**Definition:** Computer vision extracts useful information from images or video; image processing transforms or analyzes pixel data.
**Simple explanation:** Common tasks include filtering, enhancement, restoration, segmentation, feature extraction, and classification. A convolution filter combines nearby pixel values to detect or smooth image patterns.
**Example:** Image segmentation can assign each pixel to a region such as foreground or background.

## Computer graphics
**Definition:** Computer graphics creates and manipulates visual images using computational representations of geometry, color, and light.
**Simple explanation:** A graphics pipeline transforms vertices, clips geometry, rasterizes primitives into fragments, and applies shading. Translation, rotation, and scaling are geometric transformations.
**Example:** A 3D model is transformed into camera coordinates and projected onto a 2D screen before its triangles are rasterized.

## Mobile application development
**Definition:** Mobile application development creates software for phones and tablets using platform APIs and user-interface components.
**Simple explanation:** Android applications commonly use activities, intents, views, and background services. Local persistence can use SQLite; applications should account for lifecycle changes, limited resources, and varied screen sizes.
**Example:** An activity can display a screen, launch another activity with an intent, and save structured local data in SQLite.

## Blockchain and smart contracts
**Definition:** A blockchain is a replicated ledger whose records are linked cryptographically and updated according to a network protocol. A smart contract is program logic executed by a blockchain platform.
**Simple explanation:** Consensus rules determine which updates participants accept. A cryptographic hash helps detect changes to a block, but a blockchain does not by itself guarantee that input data is true or that a contract is bug-free.
**Example:** A smart contract can apply a predefined rule to record a transfer when the network accepts the transaction.

## Natural language processing and information retrieval
**Definition:** Natural language processing (NLP) develops computational methods for working with human language. Information retrieval (IR) finds documents or passages relevant to a query.
**Simple explanation:** NLP tasks include tokenization, classification, entity extraction, and language generation. An IR system can index documents and rank them using terms or semantic representations.
**Example:** A search tool can retrieve syllabus paragraphs about TCP when a student asks about transport protocols.

## Quantum computing fundamentals
**Definition:** Quantum computing uses quantum states and operations to process information. A qubit can be represented as a superposition of basis states until measurement produces an outcome.
**Simple explanation:** Quantum gates transform quantum states, and entanglement describes correlations that cannot be represented as independent classical states. Quantum algorithms do not make every computation faster; their advantages depend on the problem and algorithm.
**Example:** Grover's algorithm offers a quadratic query improvement for unstructured search under its query model.

## Machine learning model evaluation
**Definition:** Model evaluation estimates how well a trained model performs on data not used to fit it.
**Simple explanation:** A held-out test set helps estimate generalization. For classification, accuracy, precision, recall, and F1 measure different aspects; for regression, mean absolute error and mean squared error measure prediction error.
**Example:** When missing a positive case is costly, recall may matter more than overall accuracy.

## Generative AI, embeddings, and retrieval
**Definition:** Generative AI models produce new content from learned patterns. Embeddings map items such as words or passages to vectors; retrieval-augmented generation (RAG) supplies retrieved passages as context to a language model.
**Simple explanation:** Similarity between embeddings can help find related text. RAG can ground a response in provided documents, but the model may still misunderstand or misstate the retrieved material.
**Example:** A syllabus assistant can retrieve a module section about operating systems and ask an LLM to explain it in simpler language.
