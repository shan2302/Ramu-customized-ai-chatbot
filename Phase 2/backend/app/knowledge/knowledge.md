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

## A\* search algorithm (A-star)
**Definition:** A* is an informed graph-search algorithm that chooses which path to explore using `f(n) = g(n) + h(n)`. Here `g(n)` is the cost already paid from the start to node `n`, and `h(n)` estimates the remaining cost from `n` to the goal.
**Simple explanation:** A* balances progress so far with a guess of what remains. It repeatedly expands the reachable node with the lowest `f` value, updates its neighbors, and stops when the goal is selected. With a suitable admissible heuristic (one that never overestimates the true remaining cost), it finds a least-cost path under the standard graph-search assumptions.
**Example:** Suppose the route through A costs 6 in total, while the route through B costs 5. If their estimates correctly indicate those totals, A* explores the lower estimated total first and returns the cheaper route. In the 5th-semester syllabus, informed search and heuristic functions are covered in `BCS515B` (Artificial Intelligence, Module 3).

```
          Start (S)                    Goal (G)
             |                           ^
             | g=1  h=5  f=6             |
             v                           |
           [ A ] ----- h=2 --------> [ B ]
           g=3   f=8   h=3   f=8
             |                         |
             | g=1 h=4 f=8             | g=1 h=0 f=7
             v                         v
           [ C ] ------------------> [ G ]
           g=4   f=8   h=0   f=8

f(n) = g(n) + h(n)
g(n): cost already paid from Start to node n
h(n): estimated remaining cost from n to Goal
f(n): total estimated cost of the cheapest path through n

A* repeatedly expands the reachable node with the lowest f value.
With an admissible heuristic (never overestimates true cost),
A* returns a least-cost path to the goal.
```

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

## Web programming fundamentals (BCSL504)
**Definition:** The fifth-semester Web Technology Lab applies HTML5, CSS, JavaScript, AJAX, jQuery, and PHP to build web pages and small web applications.
**Simple explanation:** HTML structures a page, CSS styles it, and JavaScript adds browser behavior; AJAX exchanges data without a full page reload, while PHP handles server-side tasks.
**Example:** BCSL504 experiments include semantic HTML pages, forms, a JavaScript calculator, JSON/CSV conversions, PHP exercises, jQuery animations, and AJAX requests.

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

## Waterfall, incremental, and agile process models (BCS501)
**Definition:** Software process models structure how software is planned, built, and delivered. The waterfall model sequences phases linearly; incremental and evolutionary models deliver functionality in iterations; Agile and Extreme Programming (XP) emphasize short feedback cycles, adaptability, and collaboration.
**Simple explanation:** Waterfall suits stable, well-understood requirements, whereas Agile and XP welcome evolving requirements through frequent working releases and close customer feedback.
**Example:** In BCS501 (Software Engineering & Project Management), Module 1 covers prescriptive process models (Waterfall, Incremental, Evolutionary, Unified Process) and Module 3 covers Agile Development and Extreme Programming (XP).

## Software quality and project estimation (BCS501)
**Definition:** Software quality management evaluates product and process attributes against standards and user requirements. Project estimation uses decomposition techniques and empirical estimation models to forecast effort, cost, and schedule.
**Simple explanation:** Estimating effort early and tracking quality metrics helps teams plan realistic schedules and reduce defects before release.
**Example:** In BCS501 Module 5, students study software quality models, product vs. process quality management, decomposition techniques, and empirical estimation models.

## Error detection, CRC, and data link control (BCS502)
**Definition:** Data Link Layer error control detects or corrects transmission errors using techniques such as block coding, checksums, and Cyclic Redundancy Check (CRC) cyclic codes. Data link control handles framing, flow control, and protocols like HDLC and Point-to-Point Protocol (PPP).
**Simple explanation:** The sender appends check bits computed from the frame data; the receiver recomputes the check and requests retransmission if a mismatch indicates corruption.
**Example:** In BCS502 (Computer Networks) Module 2 and Experiment 4, students study CRC-CCITT (16-bit) polynomial error detection and HDLC/PPP framing.

## Network layer, IPv4/IPv6, and routing protocols (OSPF, BGP, RIP) (BCS502)
**Definition:** The network layer delivers packets across interconnected networks using logical addressing (IPv4 and IPv6) and unicast routing protocols: Distance Vector Routing (RIP), Link State Routing (OSPF), and Path Vector Routing (BGP).
**Simple explanation:** RIP picks routes by hop count, OSPF shares link-state maps to compute shortest paths within an autonomous system, and BGP exchanges reachability paths between autonomous systems.
**Example:** In BCS502 Module 3 and Experiment 6, students study IPv4/IPv6 datagrams, DVR/LSR/PVR, RIP, OSPF, BGP, and Bellman-Ford / path vector routing.

## TCP, UDP, and congestion control (BCS502)
**Definition:** UDP (User Datagram Protocol) is a connectionless, lightweight transport protocol without reliability guarantees, whereas TCP (Transmission Control Protocol) is connection-oriented and provides reliable ordered delivery, flow control, error control, and congestion control (such as leaky bucket traffic shaping).
**Simple explanation:** Use UDP when low overhead and speed matter more than retransmission; use TCP when every byte must arrive reliably and in order.
**Example:** In BCS502 Module 4 and Experiments 7, 8, and 10, students study TCP/IP sockets, datagram (UDP) sockets, and leaky bucket congestion control.

## Finite automata, regular expressions, and Pumping Lemma (BCS503)
**Definition:** Finite automata (DFA and NFA) are state machines that recognize regular languages, which can equivalently be described by regular expressions. The Pumping Lemma provides a necessary condition for a language to be regular (or context-free) and is used to prove that certain languages are not regular (or not context-free).
**Simple explanation:** If a language requires unbounded counting (like matching equal numbers of `a`s and `b`s in `a^n b^n`), a finite-state machine runs out of memory, and the Pumping Lemma proves it cannot be regular.
**Example:** In BCS503 (Theory of Computation), Modules 1–2 cover DFA/NFA, regular expressions, and the Pumping Lemma for regular languages, while Module 4 covers the Pumping Lemma for CFLs.

## Context-free grammars, pushdown automata, and Turing machines (BCS503)
**Definition:** A Context-Free Grammar (CFG) generates context-free languages recognized by a Pushdown Automaton (PDA) equipped with a stack. A Turing Machine (TM) uses an infinite read/write tape and models general algorithmic computation, including decidable and undecidable problems.
**Simple explanation:** Adding a stack lets a PDA handle nested structures like balanced parentheses, while a Turing machine can move left and right on a tape to simulate any general-purpose algorithm.
**Example:** In BCS503 Modules 3–5, students design CFGs, PDAs, and Turing machines and examine undecidability and the Halting Problem.

## Bresenham line algorithm and Cohen-Sutherland clipping (BCS515A)
**Definition:** Bresenham's line algorithm rasterizes a straight line on a pixel grid using only integer addition, subtraction, and bit shifts by tracking a decision parameter. Cohen-Sutherland clipping partitions 2D space into nine regions using 4-bit outcodes to clip line segments against a rectangular window.
**Simple explanation:** Bresenham avoids slow floating-point division when picking pixels along a line, and Cohen-Sutherland quickly accepts or rejects lines outside the viewport before computing intersections.
**Example:** In BCS515A (Computer Graphics), Module 2 covers Bresenham's line algorithm, Midpoint Circle algorithm, and Cohen-Sutherland / Liang-Barsky line clipping, alongside OpenGL frames in Module 3.

## Uninformed search, informed search, and first-order logic (BCS515B / BAI654D)
**Definition:** Uninformed search (BFS, DFS, uniform-cost) explores states without domain heuristics, while informed search (greedy best-first, A*) uses heuristic functions. First-Order Logic (FOL) represents objects, predicates, and quantifiers, supporting inference via unification, forward chaining, backward chaining, and resolution.
**Simple explanation:** Search algorithms find action sequences in state spaces, while FOL inference derives new conclusions from facts and rules (just like the Ramu Phase 2 inference engine).
**Example:** In BCS515B (Artificial Intelligence) Modules 2–5, students cover uninformed and informed search, propositional and first-order logic, unification, forward chaining, backward chaining, resolution, and classical planning.

## UNIX file permissions, fork(), and IPC (BCS515C)
**Definition:** UNIX protects files and directories with read/write/execute permissions for owner, group, and others (changed with `chmod` in relative or symbolic/octal modes). Process control uses `fork()` to spawn child processes, and Inter-Process Communication (IPC) coordinates processes via pipes, FIFOs, message queues, shared memory, and semaphores.
**Simple explanation:** Calling `fork()` duplicates the calling process; parent and child processes can communicate across OS-managed channels such as pipes or shared memory.
**Example:** In BCS515C (UNIX System Programming), Module 2 covers file permissions and shell redirection, while Modules 3–5 cover process control (`fork`, `exec`, `wait`), signals, and IPC.

## Lamport logical clocks and distributed coordination (BCS515D)
**Definition:** Because physical clocks on networked nodes drift, Lamport's logical clocks assign monotonically increasing timestamps using the happened-before relation (`a -> b => C(a) < C(b)`) to order events in a distributed system. Distributed coordination also includes mutual exclusion, election algorithms, consensus, and atomic commit protocols.
**Simple explanation:** Even without synchronized wall clocks, nodes update logical counters on local events and message exchanges so causal order is preserved.
**Example:** In BCS515D (Distributed Systems) Modules 3–5, students study physical clock synchronization, logical time and logical clocks, distributed mutual exclusion, elections, and distributed transactions.

## E-Waste management and sustainability (BCS508)
**Definition:** Electronic waste (e-waste) management covers the collection, recycling, safe treatment, and disposal of discarded electrical and electronic equipment to recover valuable materials and prevent toxic pollution (such as heavy metals).
**Simple explanation:** Proper e-waste rules and recycling recover metals and plastics safely while keeping hazardous substances out of soil and water.
**Example:** In BCS508 (Environmental Studies and E-Waste Management) Modules 4–5, students study solid waste management, e-waste composition, recycling processes, and environmental regulations.

## Docker, Kubernetes, and cloud virtualization (BCS601)
**Definition:** Virtualization abstracts physical hardware into virtual machines via a hypervisor, while containers (such as Docker) package applications and dependencies in lightweight isolated user spaces. Kubernetes orchestrates deployment, scaling, and management of containerized workloads across clusters.
**Simple explanation:** VMs virtualize an entire guest OS, whereas Docker containers share the host kernel for fast startup and Kubernetes automates running and scaling those containers in the cloud.
**Example:** In BCS601 (Cloud Computing), Module 2 covers virtualization, Module 3 covers AWS/GCP/Azure architectures, and Experiments 7 & 10 cover migrating a web app to Docker containers and deploying to Kubernetes Engine.

## Linear regression, decision trees, and Naive Bayes (BCS602 / BCSL606)
**Definition:** Linear and logistic regression model relationships between features and continuous or categorical targets. Decision trees recursively split data on informative features, and Naive Bayes applies Bayes' theorem with conditional independence assumptions across features.
**Simple explanation:** Regression fits predictive equations, decision trees build interpretable if-then split rules, and Naive Bayes multiplies feature probabilities to classify new examples.
**Example:** In BCS602 (Machine Learning) Modules 3–4 and BCSL606 Experiments 6–9, students study Locally Weighted Regression, Linear/Polynomial Regression, Decision Trees, and Naive Bayesian classification.

## K-Nearest Neighbors, K-Means clustering, and Q-Learning (BCS602 / BCSL606)
**Definition:** K-Nearest Neighbors (KNN) classifies a query point from the closest labeled examples; K-Means is an unsupervised clustering algorithm partitioning data into `k` clusters by distance to centroids; Q-Learning is a model-free reinforcement learning algorithm that learns action-value estimates `Q(s, a)` from rewards.
**Simple explanation:** KNN predicts from nearby neighbors, K-Means groups unlabeled data around cluster centers, and Q-Learning learns a policy by trial and reward without knowing the transition model beforehand.
**Example:** In BCS602 Modules 3 & 5, students study Weighted KNN, clustering, and Reinforcement Learning (MDP, Q-Learning, SARSA), and in BCSL606 Experiments 5 & 10 they implement KNN and k-means clustering.

## Merkle trees, Ethereum, and Hyperledger (BCS613A)
**Definition:** A Merkle tree is a binary hash tree that summarizes transactions in a block so membership can be verified efficiently. Ethereum is a programmable blockchain running smart contracts on the Ethereum Virtual Machine (EVM) with gas accounting, while Hyperledger (such as Fabric) provides permissioned enterprise blockchain architectures.
**Simple explanation:** Merkle trees let nodes verify a single transaction without downloading every detail, Ethereum supports decentralized public smart contracts, and Hyperledger targets permissioned business networks.
**Example:** In BCS613A (Blockchain Technology), Module 2 covers cryptographic primitives and Merkle trees, Module 3 covers Bitcoin and Smart Contracts, Module 4 covers Ethereum/EVM, and Module 5 covers Hyperledger Fabric.

## Morphological image processing and segmentation (BCS613B)
**Definition:** Morphological image processing extracts image components and shapes using set operations such as erosion, dilation, opening, closing, and the hit-or-miss transform. Image segmentation partitions an image into meaningful regions using edge detection, thresholding, and region growing or splitting/merging.
**Simple explanation:** Erosion shrinks foreground shapes and dilation expands them; combining them removes noise or fills gaps, while segmentation separates objects from the background.
**Example:** In BCS613B (Computer Vision), Module 3 covers edge detection, thresholding, and region-based segmentation, and Module 5 covers morphological image processing, boundary following, and prototype matching.

## Lexical analysis, LL/LR parsing, and Lex (BCS613C)
**Definition:** Lexical analysis groups source characters into tokens using regular expressions and finite automata (often generated with Lex). Syntax analysis (parsing) builds a parse tree using top-down LL(1) / recursive-descent parsers or bottom-up shift-reduce and LR/SLR parsers.
**Simple explanation:** The lexer turns raw code into tokens (keywords, identifiers, operators), and an LL or LR parser checks grammar structure before syntax-directed translation and three-address code generation.
**Example:** In BCS613C (Compiler Design), Module 1 covers syntax-directed translation, Module 2 covers lexical analysis and Lex, Module 3 covers LL(1) and shift-reduce parsing, Module 4 covers SLR/LR parsing, and Module 5 covers Three-Address Code and code generation.

## Java Servlets, JSP, and JDBC (BCS613D)
**Definition:** Java Servlets are server-side Java classes that handle HTTP requests and responses (`jakarta.servlet`) with session and cookie support. JavaServer Pages (JSP) embed Java logic and tags into HTML templates, while JDBC (Java Database Connectivity) lets Java applications connect to relational databases, run SQL statements, and read `ResultSet` rows.
**Simple explanation:** Servlets and JSP power dynamic Java web backends, and JDBC connects those Java programs to SQL databases.
**Example:** In BCS613D (Advanced Java), Modules 1–3 cover Collections, Strings, and Swing, Module 4 covers Servlets and JSP, and Module 5 covers JDBC objects and transaction processing.

## Stacks, queues, linked lists, and binary search trees (BCS654A)
**Definition:** Stacks (LIFO) and queues (FIFO, including circular, double-ended, and priority queues) are linear abstract data types; singly and circular linked lists connect nodes dynamically via pointers; binary search trees (BST) organize keys hierarchically for search, insertion, min/max, and traversals.
**Simple explanation:** Stacks track nested or LIFO operations, queues manage ordered lines, linked lists support dynamic insertion/deletion, and binary search trees enable ordered lookups.
**Example:** In BCS654A (Introduction to Data Structures), Modules 1–5 cover arrays/pointers/structures, stacks/queues, singly and circular linked lists, binary trees/BST/expression trees, and sorting/searching.

## CPU scheduling, deadlocks, and paging (BCS654B)
**Definition:** CPU scheduling allocates processor time among ready processes using algorithms such as FCFS, SJF, Priority, and Round Robin. A deadlock occurs when processes wait cyclically for resources held by one another (handled via prevention, avoidance like Banker's algorithm, or detection). Paging maps fixed-size virtual pages to physical frames for virtual memory.
**Simple explanation:** Scheduling keeps the CPU busy fairly, deadlock handling prevents permanent stalls, and paging lets programs use non-contiguous physical memory safely.
**Example:** In BCS654B (Fundamentals of Operating Systems), Modules 2–5 cover CPU scheduling, process synchronization, deadlocks, paging/segmentation, and virtual memory page replacement.

## Android activities, intents, and SQLite (BIS654C)
**Definition:** In Android mobile development, an `Activity` represents a single UI screen with lifecycle callbacks, an `Intent` passes messages to start activities or services, and `SQLite` provides embedded relational storage on the device.
**Simple explanation:** Activities display screens, Intents connect screens or system actions, and SQLite stores structured app data locally offline.
**Example:** In BIS654C (Mobile Application Development), Modules 1–5 cover Android Studio, Activities, Intents, UI layouts, Services/BroadcastReceivers, and SQLite/ContentProviders.

## Word2Vec, Hugging Face pipelines, and LangChain (BAIL657C)
**Definition:** Word2Vec learns dense vector embeddings of words from surrounding context so semantically related words lie close in vector space. Hugging Face pipelines wrap pre-trained transformer models for tasks such as sentiment analysis and summarization, while LangChain orchestrates prompt templates, document loaders, output parsers, and retrieval chains for LLM applications.
**Simple explanation:** Word2Vec turns words into numeric vectors, Hugging Face provides ready-to-run NLP models, and LangChain connects prompts, documents, and LLMs into structured apps.
**Example:** In BAIL657C (Generative AI), Experiments 1–5 cover word vectors and Word2Vec, Experiments 6–7 use Hugging Face sentiment/summarization pipelines, and Experiments 8–10 build LangChain prompt templates, Pydantic output parsers, and document Q&A chatbots.

## Tosca automated software testing (BIS657A)
**Definition:** Tricentis Tosca is a model-based test automation platform using Tosca Commander to scan application UI elements into Modules, build reusable TestStepBlocks and Data-Driven TestCases, manage synchronization (`TBox Wait`, `WaitOn`), and execute cross-browser or API test suites.
**Simple explanation:** Instead of fragile hand-coded UI scripts, Tosca scans controls into reusable modules and combines them with test data and synchronization steps.
**Example:** In BIS657A (TOSCA – Automated Software Testing), Experiments 1–12 cover Tosca Commander, scanning, dynamic objects, synchronization, reusable TestStepBlocks, conditional steps, and end-to-end test suite execution.

## Maven, Gradle, Jenkins, Ansible, and Azure DevOps (BCSL657D)
**Definition:** Maven (POM XML) and Gradle (Groovy/Kotlin DSL) are build-automation and dependency-management tools; Jenkins is a Continuous Integration server that automates build and test pipelines; Ansible automates server configuration and deployment using YAML playbooks and inventories; Azure DevOps provides cloud build and release pipelines.
**Simple explanation:** Maven/Gradle compile and package projects, Jenkins runs automated CI builds, Ansible configures target servers repeatably, and Azure DevOps manages end-to-end CI/CD pipelines.
**Example:** In BCSL657D (DevOps), Experiments 1–4 cover Maven and Gradle, Experiments 5–8 cover Jenkins CI and Ansible deployment, and Experiments 9–12 cover Azure DevOps build and release pipelines.

## Forward chaining, backward chaining, unification, and resolution (BCS515B)
**Definition:** Unification finds variable substitutions that make two logical expressions identical (with an occurs-check to avoid infinite terms). Forward chaining is data-driven inference that fires rules whose premises match known facts until a goal is reached or no new facts are derived; backward chaining is goal-driven inference that works top-down from a query to matching facts or subgoals. Resolution proves statements by refutation using conjunctive normal form and complementary literals, while classical planning searches state spaces or planning graphs for action sequences (as in Wumpus World reasoning).
**Simple explanation:** Unification binds variables (`?x -> Shantanu`), forward chaining reasons from known facts to conclusions, backward chaining works backward from the question you want to prove, and resolution detects contradictions to prove entailment.
**Example:** In BCS515B (Artificial Intelligence), Module 3 covers Wumpus World and propositional logic, Module 4 covers First-Order Logic, unification, and forward chaining, and Module 5 covers backward chaining, resolution, and classical planning.

## Leaky bucket congestion control and RSA cryptography (BCS502)
**Definition:** The leaky bucket algorithm shapes bursty network traffic into a steady output rate using a fixed-capacity buffer (dropping packets when the bucket overflows). RSA is a public-key cryptographic algorithm whose security relies on the difficulty of factoring the product of two large primes, using a public key `(e, n)` for encryption and a private key `(d, n)` for decryption.
**Simple explanation:** Leaky bucket smooths uneven packet bursts into a constant flow, while RSA encrypts messages with a recipient's public key so only the matching private key can decrypt them.
**Example:** In BCS502 (Computer Networks), Experiment 9 implements RSA encryption/decryption and Experiment 10 implements leaky bucket congestion control.

## Breadth-first search (BFS) and depth-first search (DFS) (BCS515B)
**Definition:** Breadth-first search (BFS) explores all nodes at the present depth level before moving on to nodes at the next depth level; depth-first search (DFS) explores as far as possible along each branch before backtracking. Both are uninformed search strategies that do not use domain heuristics. BFS and DFS are acronyms commonly used in exam questions.
**Simple explanation:** BFS expands level by level from the root, guaranteeing shortest-path optimality in unweighted graphs; DFS goes deep along each path, useful for exhaustive exploration and pathfinding in implicit state spaces. Both are foundational for understanding state-space search, graph connectivity, and are covered in BCS515B (Artificial Intelligence), Module 2.
**Example:** In BCS515B Modules 2–5, students cover BFS, DFS, and their applications to grid navigation, Wumpus World, and planning graphs.

## Greedy best-first search and uniform-cost search (BCS515B)
**Definition:** Greedy best-first search expands the node with the lowest heuristic estimate `h(n)` to the goal; uniform-cost search expands the node with the lowest path cost `g(n)` from the start. Both are informed/uninformed search strategies that guide exploration using node evaluation functions. Greedy best-first search is optimal only if the heuristic is admissible; uniform-cost search is optimal for finding least-cost paths in graphs with non-negative edge costs.
**Simple explanation:** Uniform-cost search finds the cheapest path from start to goal by accumulating edge costs; greedy best-first search uses a heuristic to pick the most promising node first. Both are covered in BCS515B (Artificial Intelligence), Module 2, alongside A* search which combines `f(n) = g(n) + h(n)`.
**Example:** In BCS515B, students implement uniform-cost and greedy best-first search for grid-based navigation and compare their paths against A*-optimal routes.

## Admissible heuristic and consistency (BCS515B)
**Definition:** An admissible heuristic `h(n)` never overestimates the true cost to reach the goal; a consistent (monotonic) heuristic satisfies `h(n) ≤ c(n, a, n') + h(n')` for every edge, meaning the estimated cost is no greater than the step cost plus the successor's heuristic. Admissibility ensures A* finds optimal solutions; consistency supports efficient dynamic programming within the search.
**Simple explanation:** Admissibility means the heuristic is optimistic (never overestimates), which guarantees A* returns the lowest-cost path. Consistency (also called monotonicity) ensures that the heuristic values are coherent across the state space, allowing the search algorithm to prune nodes safely and still maintain optimality.
**Example:** In BCS515B, common admissible heuristics for grid navigation include Manhattan distance and Euclidean distance; consistency is verified by checking the triangle inequality across each move.

## Markov decision process (BCS602 / BCS515B)
**Definition:** A Markov decision process (MDP) provides a mathematical framework for modeling decision-making in situations where outcomes are partly random and partly under the control of a decision-maker. An MDP is defined by states, actions, transition probabilities, rewards, and a discount factor, supporting the synthesis of policies that maximize expected cumulative reward.
**Simple explanation:** MDPs model environments where the next state depends only on the current state and action (Markov property), with probabilistic transitions and numerical rewards; reinforcement learning methods such as Q-learning and SARSA operate within the MDP framework. MDPs are studied in BCS602 (Machine Learning) and BCS515B (Artificial Intelligence).
**Example:** In BCS602 Modules 5 and BCS515B Module 5, students study MDP solutions via value iteration, policy iteration, and model-free reinforcement learning (Q-learning, SARSA).

## Propositional logic and knowledge-based agents (BCS515B)
**Definition:** Propositional logic represents knowledge as propositions that are either true or false, combined with connectives (AND, OR, NOT, implication, biconditional). A knowledge-based agent maintains a knowledge base of sentences and uses inference (model checking, theorem proving) to decide what action to take. A sentence is entailed by a knowledge base if it is true in every model where the knowledge base is true.
**Simple explanation:** The agent stores facts as true/false statements and derives new conclusions by checking whether the conclusion holds in all possible worlds consistent with the known facts.
**Example:** In BCS515B Module 3, students study Wumpus World reasoning with propositional logic, including the breeze/pit and stench/wumpus sensor relationships.

## First-order logic: syntax, semantics, and inference (BCS515B)
**Definition:** First-order logic (FOL) extends propositional logic with objects, functions, predicates, variables, and quantifiers (universal `∀` and existential `∃`). Inference in FOL uses unification (finding substitutions that make expressions identical), forward chaining (data-driven), backward chaining (goal-driven), and resolution (proof by refutation in conjunctive normal form).
**Simple explanation:** FOL lets you talk about objects and relationships (e.g., `prepared(Shantanu, AI)`), bind variables, and mechanically prove whether a query follows from known facts and rules.
**Example:** Unification binds `?x` to `Shantanu`; forward chaining fires rules whose premises match known facts; backward chaining works top-down from the query; resolution proves entailment by contradiction.

## Classical planning and state-space search (BCS515B)
**Definition:** Classical planning defines a planning problem by an initial state, a goal state, and a set of actions with preconditions and effects. Planning as state-space search searches forward from the initial state or backward from the goal through action sequences; planning graphs provide a relaxed, polynomial-size structure for heuristic estimates and mutual-exclusion reasoning.
**Simple explanation:** A plan is a sequence of actions that transforms the initial state into a state satisfying the goal, respecting each action's preconditions.
**Example:** In BCS515B Module 5, students study planning graphs, state-space search, and algorithms such as Graphplan.

## Wumpus World (BCS515B)
**Definition:** The Wumpus World is a grid-based benchmark environment for knowledge-based agents. The agent perceives stench (adjacent to Wumpus), breeze (adjacent to pit), glitter (gold), bump, and scream, and must use propositional logic to infer safe squares, locate the gold, avoid the Wumpus and pits, and exit the cave.
**Simple explanation:** The agent combines percepts with logical rules (e.g., a breeze means a neighboring pit) to prove which squares are safe before moving.
**Example:** Covered in BCS515B Module 3 as the running example for logical agents and propositional reasoning.

## Informed versus uninformed search (BCS515B)
**Definition:** Uninformed search (BFS, DFS, uniform-cost) explores the state space without domain-specific heuristics. Informed search (greedy best-first, A*) uses a heuristic function `h(n)` to guide expansion toward the goal. A* combines `f(n) = g(n) + h(n)` and, with an admissible heuristic, is both complete and optimal.
**Simple explanation:** Uninformed search is blind but simple; informed search uses problem knowledge to find solutions faster, often with optimality guarantees when the heuristic never overestimates.
**Example:** BFS/DFS in Module 2; greedy, UCS, and A* in Module 2 of BCS515B.

## Expert systems and knowledge representation (BCS515B / BAI654D)
**Definition:** An expert system is an AI program that emulates the decision-making ability of a human expert using a knowledge base (facts and rules) and an inference engine. Knowledge representation encodes domain knowledge so the engine can draw conclusions, often using production rules of the form IF condition THEN action.
**Simple explanation:** Facts state what is true; rules state what to conclude when conditions hold; the inference engine chains rules to answer queries and explain its reasoning.
**Example:** Ramu Phase 2 itself is a small expert system: verified syllabus facts plus first-order rules, answered by forward or backward chaining.
