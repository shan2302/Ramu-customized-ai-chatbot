# Sixth-Semester Syllabus Inventory

Extracted and organized from all 49 pages of the supplied syllabus. Original order, course codes, module headings, practical alternatives, and repeated or unusual source wording are retained as closely as possible. The inventory includes academic course objectives/outcomes, syllabus modules, lab experiments, assignments, and prescribed learning resources; administrative assessment rules are omitted.

## Courses identified

1. CLOUD COMPUTING — BCS601
2. MACHINE LEARNING — BCS602
3. Blockchain Technology — BCS613A
4. COMPUTER VISION — BCS613B
5. COMPILER DESIGN — BCS613C
6. ADVANCED JAVA — BCS613D
7. INTRODUCTION TO DATA STRUCTURES — BCS654A
8. FUNDAMENTALS OF OPERATING SYSTEMS — BCS654B
9. MOBILE APPLICATION DEVELOPMENT — BIS654C
10. INTRODUCTION TO ARTIFICIAL INTELLIGENCE — BAI654D
11. Machine Learning lab — BCSL606
12. TOSCA – Automated Software testing — BIS657A
13. Generative AI — BAIL657C
14. DEVOPS — BCSL657D

---

# SUBJECT 1: CLOUD COMPUTING

- Course Code: BCS601
- Semester: 6
- Course Type: Theory/Practical (IPCC)

## Course objectives

- Introduce the rationale behind the cloud computing revolution and the business drivers.
- Understand various models, types and challenges of cloud computing.
- Understand the design of cloud native applications, the necessary tools and the design tradeoffs.
- Realize the importance of Cloud Virtualization, Abstraction`s, Enabling Technologies and cloud security.

## Module 1: Module-1

1. **Distributed System Models and Enabling Technologies:** Scalable Computing Over the Internet; Technologies for Network Based Systems; System Models for Distributed and Cloud Computing; Software Environments for Distributed Systems and Clouds; Performance; Security and Energy Efficiency.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 1: 1.1 to 1.5

## Module 2: Module-2

1. **Virtual Machines and Virtualization of Clusters and Data Centers:** Implementation Levels of Virtualization; Virtualization Structure/Tools and Mechanisms; Virtualization of CPU/Memory and I/O devices; Virtual Clusters and Resource Management; Virtualization for Data Center Automation.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 3: 3.1 to 3.5

## Module 3: Module-3

1. **Cloud Platform Architecture over Virtualized Datacenters:** Cloud Computing and Service Models; Data Center Design and Interconnection Networks; Architectural Design of Compute and Storage Clouds; Public Cloud Platforms: GAE, AWS and Azure; Inter-Cloud Resource Management.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 4: 4.1 to 4.5

## Module 4: Module-4

1. **Cloud Security:** Top concern for cloud users; Risks; Privacy Impact Assessment; Cloud Data Encryption; Security of Database Services; OS security; VM Security; Security Risks Posed by Shared Images and Management OS; XOAR; A Trusted Hypervisor; Mobile Devices and Cloud Security.
2. **Cloud Security and Trust Management:** Cloud Security Defense Strategies; Distributed Intrusion/Anomaly Detection; Data and Software Protection Techniques; Reputation-Guided Protection of Data Centers.

**Prescribed Textbook/Sections:**

- Textbook 2: Chapter 11: 11.1 to 11.3, 11.5 to 11.8, 11.10 to 11.14
- Textbook 1: Chapter 4: 4.6

## Module 5: Module-5

1. **Cloud Programming and Software Environments:** Features of Cloud and Grid Platforms; Parallel and Distributed Computing Paradigms; Programming Support for Google App Engine; Programming on Amazon AWS and Microsoft; Emerging Cloud Software Environments.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 6: 6.1 to 6.5

## Practical Components

### Experiment 1

Creating a Virtual Machine: Configure and deploy a virtual machine with specific CPU and memory requirements in Google Cloud.

**OR**

Exploring AWS CloudShell and the AWS Cloud9 IDE.

### Experiment 2

Getting Started with Cloud Shell and gcloud: Discover the use of gcloud commands to manage Google Cloud resources from Cloud Shell.

**OR**

Working with Amazon S3Orchestrating Serverless Functions with AWS Step Functions.

### Experiment 3

Cloud Functions: Create and deploy a Cloud Function to automate a specific task based on a Cloud Storage event.

**OR**

Working with Amazon DynamoDB.

### Experiment 4

App Engine: Deploy a web application on App Engine with automatic scaling enabled.

**OR**

Developing REST APIs with Amazon API Gateway.

### Experiment 5

Cloud Storage: Qwikstart: Google Cloud Storage provides scalable and secure object storage for managing data, accessible via the Cloud Console or gsutil CLI.

**OR**

Creating Lambda Functions Using the AWS SDK for Python.

### Experiment 6

Cloud SQL for MySQL: Discover how Google Cloud SQL for MySQL provide automated management and high availability for MySQL databases?

**OR**

Migrating a Web Application to Docker Containers.

### Experiment 7

Cloud Pub/Sub: Experiment how Google Cloud Pub/Sub facilitate real-time messaging and communication between distributed applications.

**OR**

Caching Application Data with ElastiCache, Caching with Amazon CloudFronT, Caching Strategies.

### Experiment 8

Multiple VPC Networks: Explore benefits of using multiple VPC networks in Google Cloud for organizing and isolating resources.

**OR**

Implementing CloudFront for Caching and Application Security.

### Experiment 9

Cloud Monitoring: Discover how Cloud Monitoring help in tracking and analyzing the performance and health of cloud resources?

**OR**

Orchestrating Serverless Functions with AWS Step Functions.

### Experiment 10

Kubernetes Engine: Qwik Start: Deploy a containerized application to a Kubernetes Engine cluster.

**OR**

Automating Application Deployment Using a CI/CD Pipeline.

## Complex Experiments (Not for CIE)

1. **Create and Manage Cloud Resources: Challenge Lab:** In this lab, Students will use the Google Cloud Console and the gcloud command-line tool to create and manage various cloud resources. Start by provisioning virtual machines with specific configurations, such as CPU and memory requirements, and setting up storage buckets for data persistence. Students also manage IAM roles to control access to these resources, ensuring that only authorized users can perform actions. The lab emphasizes the importance of understanding the relationships between different Google Cloud services and how to configure them to work together effectively. Successful completion requires a careful approach to resource management, including monitoring, security settings, and cost optimization.
2. **Set Up an App Dev Environment on Google Cloud: Challenge Lab:** This lab focuses on setting up a complete development environment on Google Cloud, starting with configuring Cloud Shell and installing the necessary development tools. Students work with Cloud SDK and other programming languages or frameworks required for your application. After setting up the environment, Deploy a sample application to test the configuration and ensure that the environment is fully functional. This lab highlights the importance of creating a robust and scalable environment that can support continuous development and deployment processes. Additionally, you must ensure that the environment is optimized for performance and ready to handle real-world application development and testing on Google Cloud.

**Course outcomes:**

1. Describe various cloud computing platforms and service providers.
2. Illustrate the significance of various types of virtualization.
3. Identify the architecture, delivery models and industrial platforms for cloud computing based applications.
4. Analyze the role of security aspects in cloud computing.
5. Demonstrate cloud applications in various fields using suitable cloud platforms.

**Activity-Based / Practical-Based Learning:**

- Installation of virtualization software (Virtual box, Xen etc..) and run applications with different OS. - 10 Marks

**Suggested Learning Resources:**

- Kai Hwang, Geoffrey C Fox, and Jack J Dongarra, *Distributed and Cloud Computing*, Morgan Kaufmann, Elsevier 2012
- Dan C. Marinescu, *Cloud Computing Theory and Practice*, Morgan Kaufmann, 2nd Edition, Elsevier 2018
- Google Cloud Teaching Resources – LMS [for practical component]
- AWS Cloud Developing – AWS Academy Courses [for practical component]
- Rajkumar Buyya, Christian Vecchiola, and Thamrai Selvi, *Mastering Cloud Computing* McGrawHill Education, 1st Edition, 2017
- Toby Velte, Anthony Velte, *Cloud Computing: A Practical Approach*, McGraw-Hill Education, 2017.
- George Reese, *Cloud Application Architectures: Building Applications and Infrastructure in the Cloud*, O'Reilly Publication, 1st Edition, 2009
- John Rhoton, *Cloud Computing Explained: Implementation Handbook for Enterprises*, Recursive Press, 2 nd Edition, 2009.
- https://freevideolectures.com/course/4639/nptel-cloud-computing/1.
- https://www.youtube.com/playlist?list=PLShJJCRzJWxhz7SfG4hpaBD5bKOloWx9J
- https://www.youtube.com/watch?v=EN4fEbcFZ_E
- https://www.youtube.com/watch?v=RWgW-CgdIk0
- https://www.geeksforgeeks.org/virtualization-cloud-computing-types/
- https://www.javatpoint.com/cloud-service-provider-companies

---

# SUBJECT 2: MACHINE LEARNING

- Course Code: BCS602
- Semester: 6
- Course Type: Theory

## Course objectives

- To introduce the fundamental concepts and techniques of machine learning.
- To understanding of various types of machine learning and the challenges faced in real-world applications.
- To familiarize the machine learning algorithms such as regression, decision trees, Bayesian models, clustering, and neural networks.
- To explore advanced concept like reinforcement learning and provide practical insight into its applications.
- To enable students to model and evaluate machine learning solutions for different types of problems.

## Module 1: Module-1

1. **Introduction:** Need for Machine Learning; Machine Learning Explained; Machine Learning in Relation to other Fields; Types of Machine Learning; Challenges of Machine Learning; Machine Learning Process; Machine Learning Applications.
2. **Understanding Data – 1:** Introduction; Big Data Analysis Framework; Descriptive Statistics; Univariate Data Analysis and Visualization.

**Prescribed Textbook/Sections:**

- Chapter-1, 2 (2.1-2.5)

## Module 2: Module-2

1. **Understanding Data – 2:** Bivariate Data and Multivariate Data; Multivariate Statistics; Essential Mathematics for Multivariate Data; Feature Engineering and Dimensionality Reduction Techniques.
2. **Basic Learning Theory:** Design of Learning System; Introduction to Concept of Learning; Modelling in Machine Learning.

**Prescribed Textbook/Sections:**

- Chapter-2 (2.6-2.8, 2.10), Chapter-3 (3.3, 3.4, 3.6)

## Module 3: Module-3

1. **Similarity-based Learning:** Nearest-Neighbor Learning; Weighted K-Nearest-Neighbor Algorithm; Nearest Centroid Classifier; Locally Weighted Regression (LWR).
2. **Regression Analysis:** Introduction to Regression; Introduction to Linear Regression; Multiple Linear Regression; Polynomial Regression; Logistic Regression.
3. **Decision Tree Learning:** Introduction to Decision Tree Learning Model; Decision Tree Induction Algorithms.

**Prescribed Textbook/Sections:**

- Chapter-4 (4.2-4.5), Chapter-5 (5.1-5.3, 5.5-5.7), Chapter-6 (6.1, 6.2)

## Module 4: Module-4

1. **Bayesian Learning:** Introduction to Probability-based Learning; Fundamentals of Bayes Theorem; Classification Using Bayes Model; Naïve Bayes Algorithm for Continuous Attributes.
2. **Artificial Neural Networks:** Introduction; Biological Neurons; Artificial Neurons; Perceptron and Learning Theory; Types of Artificial Neural Networks; Popular Applications of Artificial Neural Networks; Advantages and Disadvantages of ANN; Challenges of ANN.

**Prescribed Textbook/Sections:**

- Chapter-8 (8.1-8.4), Chapter-10 (10.1-10.5, 10.9-10.11)

## Module 5: Module-5

1. **Clustering Algorithms:** Introduction to Clustering Approaches; Proximity Measures; Hierarchical Clustering Algorithms; Partitional Clustering Algorithm; Density-based Methods; Grid-based Approach.
2. **Reinforcement Learning:** Overview of Reinforcement Learning; Scope of Reinforcement Learning; Reinforcement Learning as Machine Learning; Components of Reinforcement Learning; Markov Decision Process; Multi-Arm Bandit Problem and Reinforcement Problem Types; Model-based Learning; Model Free Methods; Q-Learning; SARSA Learning.

**Prescribed Textbook/Sections:**

- Chapter -13 (13.1-13.6), Chapter-14 (14-1-14.10)

**Course outcomes:**

1. Describe the machine learning techniques, their types and data analysis framework.
2. Apply mathematical concepts for feature engineering and perform dimensionality reduction to enhance model performance.
3. Develop similarity-based learning models and regression models for solving classification and prediction tasks.
4. Build probabilistic learning models and design neural network models using perceptrons and multilayer architectures.
5. Utilize clustering algorithms to identify patterns in data and implement reinforcement learning techniques.

**Activity-Based / Practical-Based Learning:**

- Practical Assignment: Implementation of Practical Exercises Chapter 2: Q1-Q4, Chapter 3: Q1, Chapter-4: Q1, Chapter-7: Q1, Chapter-8: Q1 - 10 Marks. (Note: Refer to Reference book 1 for programming assignments https://www.universitiespress.com/resources?id=9789393330697)
- Course project: By considering suitable machine learning-based real-world application problem [15 Marks]

**Suggested Learning Resources:**

- S Sridhar, M Vijayalakshmi, “Machine Learning”, OXFORD University Press 2021, First Edition.
- Murty, M. N., and V. S. Ananthanarayana. *Machine Learning: Theory and Practice*, Universities Press, 2024.
- T. M. Mitchell, “Machine Learning”, McGraw Hill, 1997.
- Burkov, Andriy. *The hundred-page machine learning book*. Vol. 1. Quebec City, QC, Canada: Andriy Burkov, 2019.
- https://www.universitiespress.com/resources?id=9789393330697
- https://www.drssridhar.com/?page_id=1053
- Machine Learning Tutorials: https://www.geeksforgeeks.org/machine-learning/
- Machine Learning Tutorials: https://www.tutorialspoint.com/machine_learning/index.htm
- Python for Machine Learning: https://www.w3schools.com/python/python_ml_getting_started.asp
- Introduction to Machine Learning: https://onlinecourses.nptel.ac.in/noc22_cs29/preview

---

# SUBJECT 3: Blockchain Technology

- Course Code: BCS613A
- Semester: 6
- Course Type: Theory

## Course objectives

- To Understand Blockchain terminologies with its applications. design
- To learn working principles of Blockchain and methodologies used in Bitcoin
- To gain knowledge on Ethereum Network, Wallets, Nodes, Smart contract & DApps
- To learn blockchain Based Application Architecture using Hyperledger and the Smart Contract Lifecycle

## Module 1: Module-1

1. Distributed systems; CAP theorem; Byzantine Generals problem; Consensus.
2. **The history of blockchain:** Introduction to blockchain; Various technical definitions of blockchains; Generic elements of a blockchain; Features of a blockchain; Applications of blockchain technology; Tiers of blockchain technology; Consensus in blockchain; CAP theorem and blockchain; Benefits and limitations of blockchain.

**Prescribed Textbook/Sections:**

- Chapter 1

## Module 2: Module-2

1. **Decentralization using blockchain:** Methods of decentralization; Blockchain and full ecosystem decentralization; Smart contract; Decentralized organizations; Decentralized autonomous organizations; Decentralized autonomous corporations; Decentralized autonomous societies; Decentralized applications; Platforms for decentralization.
2. **Cryptographic primitives:** Symmetric cryptography; Asymmetric cryptography; Public and private keys; Hash functions:
   - Compression of arbitrary messages into fixed length digest
   - Easy to compute
   - Pre-image resistance
   - Second pre-image resistance
   - Collision resistance
   - Message Digest (MD)
   - Secure Hash Algorithms (SHAs)
   - Merkle trees
   - Patricia trees
   - Distributed hash tables (DHTs)
   - Digital signatures
   - Elliptic Curve Digital signature algorithm (ECDSA)

**Prescribed Textbook/Sections:**

- Chapter 2, Chapter 3: pg:56-105

## Module 3: Module-3

1. **Bitcoin:** Bitcoin definition; Transactions; The transaction life cycle; The transaction structure; Types of transaction; The structure of a block; The structure of a block header; The genesis block; The bitcoin network; Wallets.
2. **Smart Contracts:** History; Definition; Ricardian contracts; Smart contract templates; Oracles; Smart Oracles; Deploying smart contracts on a blockchain; The DAO.

**Prescribed Textbook/Sections:**

- Chapter 4:pg:111-148, Chapter 6

## Module 4: Module-4

1. **Ethereum 101:** Introduction; Ethereum clients and releases; The Ethereum stack; Ethereum blockchain; Currency (ETH and ETC); Forks; Gas; The consensus mechanism; The world state; Transactions; Contract creation transaction; Message call transaction; Elements of the Ethereum blockchain; Ethereum virtual machine (EVM); Accounts; Block; Ether; Messages; Mining; The Ethereum network.
2. **Hands-on:** Clients and wallets –Geth.

**Prescribed Textbook/Sections:**

- Chapter 7: pg: 210-227, 235-269

## Module 5: Module-5

1. Hyperledger; Hyperledger as a protocol; Fabric; Hyperledger Fabric; Sawtooth lake; Corda.

**Prescribed Textbook/Sections:**

- Chapter 9

**Course outcomes:**

1. Explain the Blockchain terminologies with its applications. design
2. Illustrate the working principles of Blockchain and the Smart Contract Lifecycle.
3. Demonstrate the principles and methodologies used in Bitcoin.
4. Develop Ethereum Network, Wallets, Nodes, Smart contract and DApps.
5. Make use of Hyperledger in Blockchain Based Application Architecture.

**Activity-Based / Practical-Based Learning:**

- Course Project: Covers the implementation of the major concepts outlined in the syllabus– 25 Marks

**Suggested Learning Resources:**

- Imran Bashir. “Mastring BlockChain”, Third Edition, Packt – 2020.
- Andreas M. , *Mastering Bitcoin: Programming the Open Blockchain* – O’rielly – 2017.
- https://nptel.ac.in/courses/106104220
- https://www.geeksforgeeks.org/blockchain/
- https://www.tutorialspoint.com/blockchain/index.htm

---

# SUBJECT 4: COMPUTER VISION

- Course Code: BCS613B
- Semester: 6
- Course Type: Theory

## Course objectives

- CLO1: To understand the fundamentals of computer vision and digital image processing
- CLO2: To introduce the processes involved image enhancement and restoration.
- CLO3: To facilitate the students to gain understanding color image processing and morphology.
- CLO5: To impart the knowledge of image segmentation and object recognition techniques.

## Module 1: Module-1

1. **Introduction:** What is computer vision? A brief history.
2. **Image Formation:** Photometric image formation; The digital camera.
3. **Image processing:** Point operators; Linear filtering.

**Prescribed Textbook/Sections:**

- Textbook-1: Chap-1 (1.1, 1.2), Chap-2 (2.2, 2.3), Chap-3 (3.1, 3.2)

## Module 2: Module-2

1. **Image processing:** More neighborhood operators; Fourier transforms; Pyramids and wavelets; Geometric transformations.

**Prescribed Textbook/Sections:**

- Textbook-1: Chap- 3 (3.3 - 3.6)

## Module 3: Module-3

1. **Image Restoration and Reconstruction:** A model of Image degradation/restoration process; restoration in the presence of noise only; periodic noise reduction by frequency domain filtering.
2. **Image Segmentation:** Fundamentals; Point, Line and edge detection; thresholding (Foundation & Basic global thresholding only); Segmentation by region growing & region splitting & merging.

**Prescribed Textbook/Sections:**

- Textbook-2: Chap-5 (5.1 to 5.4), Chap-10 (10.1 to 10.3.2, 10.4)

## Module 4: Module-4

1. **Color Image Processing:** Color fundamentals; color models; Pseudocolor image processing; full color image processing; color transformations; color image smoothing and sharpening; Using color in image segmentation; Noise in color images.

**Prescribed Textbook/Sections:**

- Textbook-2: Chap-6 (6.1-6.8)

## Module 5: Module-5

1. **Morphological Image Processing:** Preliminaries; Erosion and Dilation; opening and closing; Hit-or-miss transform; some basic morphological algorithms.
2. **Feature Extraction:** Background; Boundary preprocessing (Boundary following & Chain codes only).
3. **Image pattern Classification:** Background; Patterns and classes; Pattern classification by prototype matching (Minimum distance classifier only).

**Prescribed Textbook/Sections:**

- Textbook-2: Chap -9 (9.1-9.5), Chap-11(11.1-11.2.2), Chap-12 (12.1-12.3.1)

**Course outcomes:**

1. Explain the fundamentals of computer vision and its applications.
2. Apply the image enhancement techniques for smoothing and sharpening of images.
3. Compare the different image restoration and segmentation techniques.
4. Demonstrate the smoothing and sharpening techniques for color images.
5. Explain morphological, feature extraction, and pattern classification techniques for object recognition.

**Academic implementation requirement:**

- Implementation of Image processing and video processing techniques in Java/Python/Matlab is recommended.

**Activity-Based / Practical-Based Learning:**

- Programming Assignment-1: Implementation of important concepts of Image enhancement (point & filters) and restoration techniques with C++/Java/Python - 10 Marks
- Programming Assignment-2: Implementation of segmentation, Morphological and color image processing techniques with C++/Java/Python - 15 Marks

**Suggested Learning Resources:**

- Richard Szeliski, *Computer Vision: Algorithms and Applications (Texts in Computer Science)*, 2nd Edition, 2022, Springer.
- Rafael C G., Woods R E. and Eddins S L, *Digital Image Processing*, Pearson, 4th edition, 2019.
- David Forsyth and Jean Ponce, *Computer Vision: A Modern Approach*, 2nd Edition, Pearson, 2015.
- Reinhard Klette, *Concise Computer Vision - An Introduction into Theory and Algorithms*, Springer, 2014.
- Virtual Labs: https://cse19-iiith.vlabs.ac.in/
- https://onlinecourses.nptel.ac.in/noc21_ee78/preview
- Introduction to Machine Vision: https://www.youtube.com/watch?v=tY2gczObpfU
- https://coral.ise.lehigh.edu/optml/files/2019/10/OptML_CV_tutorial_1_compressed.pdf

---
# SUBJECT 5: COMPILER DESIGN

- Course Code: BCS613C
- Semester: 6
- Course Type: Theory

## Course objectives

- Understand the working of language processors.
- Apply different phases of designing a compiler.
- Illustrate lexical analysis.
- Explain the need of real time operating system for embedded system applications.

## Module 1: Module-1

1. **Introduction:** Language Processors; The structure of Compiler; The evolution of Programming Languages; The science of Building a Compiler; Applications of Compiler Technology; Programming Language Basics.
2. **A Simple Syntax Directed Translator:** Introduction; Syntax Definition; Syntax Directed Translation; Parsing.

**Prescribed Textbook/Sections:**

- Chapter 1: 1.1,1.2,1.3,1.4,1.5,1.6,1.7
- Chapter 2: 2.1,2.2,2.3,2.4

## Module 2: Module-2

1. **Lexical Analysis:** The Role of Lexical Analyzer; Input buffering; Specification of Tokens; Recognition of Tokens; The lexical Analyzer Generator Lex.
2. **Syntax Analysis:** Introduction; Context Free Grammars; Writing a Grammar.

**Prescribed Textbook/Sections:**

- Chapter 3: 3.1,3.2,3.3,3.4,3.5
- Chapter 4: 4.1 4.2 4.3

## Module 3: Module-3

1. **Top-Down Parsing:** Recursive Descent Parsing; First and Follow; LL(1) Grammars.
2. **Bottom Up Parsing:** Reductions; Handle Pruning; Shift Reduce Parsing.

**Prescribed Textbook/Sections:**

- Chapter 4: 4.4, 4.5

## Module 4: Module-4

1. **Introduction to LR Parsing:** Simple LR; LR Parsing Algorithm; Construction of SLR parsing Tables; Viable Prefixes.
2. **Syntax Directed Definitions:** Evaluation Orders for SDD.

**Prescribed Textbook/Sections:**

- Chapter 5: 5.1,5.2

## Module 5: Module-5

1. Variants of Syntax Trees.
2. Three Address Code.
3. Types and Declarations.
4. **Control Flow Code generation:** Issues in the Design of a Code Generator; The target language.

**Prescribed Textbook/Sections:**

- Chapter 6: 6.1,6.2,6.3,6.6
- Chapter 8:8.1,8.2

**Course outcomes:**

1. Understand the different phases of compiler design techniques.
2. Analyse the working of lexical analyser in design of compilers.
3. Design syntax analyser using top down and bottom up approaches.
4. Illustrate syntax-directed translation for a given grammar.
5. Explain intermediate code representation and code generation of compilers.

**Activity-Based / Practical-Based Learning:**

- Students are expected (in group of 2) to develop scanner and parser for simple programming syntax (C/Java) - 25 Marks

**Suggested Learning Resources:**

- *Compilers: Principles, Techniques, and Tools*, A. Aho, M. Lam, R. Sethi, and J. Ullman.,2nd Edition, Pearson.
- http://www.digimat.in/nptel/courses/video/106104123/L01.html

---

# SUBJECT 6: ADVANCED JAVA

- Course Code: BCS613D
- Semester: 6
- Course Type: Theory

**Course note:** Students who have not opted for Java course in earlier semester, student has to undergo a bridge course on basics of java before the commencement of 6th SEM.

## Course objectives

- CLO 1. Understanding the fundamentals of collection framework.
- CLO 2. Demonstrate the fundamental concepts of String operations and Swing applications.
- CLO 3. Design and develop web applications using Java servlets and JSP.
- CLO 4. Apply database interaction through Java database Connectivity.

## Module 1: MODULE-1

1. **The collections and Framework:** Collections Overview; The Collection Interfaces; The Collection Classes; accessing a collection Via an Iterator; Storing User Defined Classes in Collections; The Random Access Interface; Working with Maps; Comparators; The Collection Algorithms; Arrays; The legacy Classes and Interfaces; Parting Thoughts on Collections.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch. 20

## Module 2: MODULE-2

1. **String Handling:** The String Constructors; String Length; Special String Operations; Character Extraction; String Comparison; Searching Strings; Modifying a String; Data Conversion Using valueOf( ); Changing the Case of Characters Within a String; joining strings; Additional String Methods; StringBuffer; StringBuilder.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 18

## Module 3: MODULE-3

1. **Introducing Swing:** The Origin of Swing; Swing Is Built on AWT; Two Key Swing Features; The MVC Connection; Components and Containers; The Swing Packages; A Simple Swing Application; Event Handling; Painting in Swing.
2. **Exploring Swing:** JLabel and ImageIcon; JTextField; The Swing Buttons-JButton; JToggleButton; Check Boxes; Radio Buttons.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 32 and Ch. 33

## Module 4: MODULE-4

1. **Introducing servlets:** Background; The Life Cycle of a Servlet; Using Tomcat for Servlet Development; A simple Servlet; The Servlet API; The Jakarta. Servlet Package; Reading Servlet Parameter; The Jakarta.servlet.http package; Handling HTTP Requests and Responses; Using Cookies; Session Tracking.
2. **Java Server Pages (JSP):** JSP tags; Variables and Objects; Methods; Control statements; Loops; Request String; Parsing other information; User sessions; Cookies; Session Objects.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 36
- Text Book 2: Ch 11

## Module 5: MODULE-5

1. **JDBC Objects:** The Concept of JDBC; JDBC Driver Types; JDBC Packages; A Brief Overview of the JDBC process; Database Connection; Associating the JDBC/ODBC Bridge with the Database; Statement Objects; ResultSet; Transaction Processing; Metadata; Data types; Exceptions.

**Prescribed Textbook/Sections:**

- Text Book 2: Ch 06

**Course outcomes:**

- CO 1. Apply appropriate collection class/interface to solve the given problem.
- CO 2. Demonstrate the concepts of String operations in Java.
- CO 3. Apply the concepts of Swings to build Java applications.
- CO 4. Develop web based applications using Java servlets and JSP.
- CO 5. Use JDBC to build database applications.

**Activity-Based / Practical-Based Learning:**

- Programming assignments on Strings, Collections and Swings (15 marks)
- Programming assignments on Serverts and JDBC (10 marks)

**Suggested Learning Resources:**

- Herbert Schildt: *JAVA the Complete Reference*. Twelfth Edition, Tata McGraw-Hill.
- Jim Keogh, *The Complete Reference J2EE*, Tata McGraw-Hill 2007
- Y. Daniel Liang: *Introduction to JAVA Programming*, 7th Edition, Pearson Education, 2007.
- Stephanie Bodoff et al: *The J2EE Tutorial*, 2nd Edition, Pearson Education,2004.
- Uttam K Roy, *Advanced JAVA programming*, Oxford University press, 2015.
- https://nptel.ac.in/courses/106/105/106105191/
- https://nptel.ac.in/courses/106/105/106105225/
- https://youtu.be/qGMxs-PbFPk

---

# SUBJECT 7: INTRODUCTION TO DATA STRUCTURES

- Course Code: BCS654A
- Semester: 6
- Course Type: Theory

## Course objectives

- Introduce primitive and non-primitive data structures.
- Understand the various types of data structure along their operations.
- Study various searching and sorting algorithms.
- Assess appropriate data structures during program development / problem solving.

## Module 1: Module-1

1. **Arrays:** Introduction; One-Dimensional Arrays; Two-Dimensional Arrays; Initializing Two-Dimensional Arrays; Multidimensional arrays.
2. **Pointers:** Introduction; Pointer Concepts; Accessing Variables through Pointers; Pointer Applications; Dynamic Memory Allocation Functions.
3. **Structures and Unions:** Introduction; Declaring Structures; Giving Values to Members; Structure Initialization; Comparison of Structure Variables; Arrays of Structures; Arrays within Structures; Nested Structures; Unions; Size of Structures.

**Prescribed Textbook/Sections:**

- Textbook 1: Ch. 8.1 to 8.5, Ch. 12.1 to 12.8, 12.10, 12.11.
- Textbook 2: Ch. 2.1 to 2.3, 2.5, 2.9.

## Module 2: Module-2

1. **Stacks:** Introduction; Stack Operations; Stack Implementation using Arrays; Applications of Stacks.
2. **Queues:** Introduction; Queue Operations; Queue Implementation using Arrays; Different Types of Queues:
   - Circular Queues
   - Double-Ended Queues
   - Priority Queues
   - Applications of Queues

**Prescribed Textbook/Sections:**

- Textbook 2: Ch. 6.1 to 6.3, Ch. 8.1 to 8.2.

## Module 3: Module-3

1. **Linked Lists:** Introduction; Singly Linked List; Self-Referential Structures; Operations on Singly Linked Lists: Insert-Delete-Display; Implementation of Stacks and Queues using Linked List; Concatenate two Lists; Reverse a List without Creating a New Node; Static Allocation Vs Linked Allocation.
2. **Circular Singly Linked List:** Introduction; Operations: Insert-Delete-Display.

**Prescribed Textbook/Sections:**

- Textbook 2: Ch. 9.1 to 9.2, 9.3 (Only 9.3.1 to 9.3.5, 9.3.11 to 9.3.12), 9.4 to 9.5.

## Module 4: Module-4

1. **Trees:** Introduction; Basic Concepts; Representation of Binary Trees; Operations on Binary Trees: Insertion-Traversals-Searching-Copying a Tree; Binary Search Trees; Operations on Binary Search Trees: Insertion-Searching-Find Maximum and Minimum Value-Count Nodes; Expression Trees.

**Prescribed Textbook/Sections:**

- Textbook 2: Ch. 10.1 to 10.4, 10.5 (Only 10.5.1, 10.5.2, 10.5.3.1, 10.5.3.2, 10.5.3.4), 10.6.3.

## Module 5: Module-5

1. **Sorting:** Introduction; Bubble Sort; Selection Sort; Insertion Sort.
2. **Searching:** Introduction; Linear Search; Binary Search.

**Prescribed Textbook/Sections:**

- Textbook 1: Ch. 17.1, 17.2.6, 17.3.2.
- Textbook 2: Ch. 11.1 to 11.3, 11.10.1.

**Course outcomes:**

1. Develop C programs utilizing fundamental concepts such as arrays, pointers and structures.
2. Apply data structures like stacks and queues to solve problems.
3. Develop C programs using linked lists and their various types.
4. Explain the fundamental concepts of trees and their practical applications.
5. Demonstrate different sorting and searching algorithms and determine their algorithmic complexities.

**Activity-Based / Practical-Based Learning:**

- Develop C programs that focus on Data Structure concepts such as arrays, pointers, structures, stacks, queues, linked lists, trees as well as, sorting and searching algorithms (25 Marks).

**Suggested Learning Resources:**

- E Balagurusamy, “C Programming and Data Structures”, 4th Edition, McGraw-Hill, 2007.
- A M Padma Reddy, “Systematic Approach to Data Structures using C”, 9th Revised Edition, Sri Nandi Publications, 2009.
- Ellis Horowitz and Sartaj Sahni, “Fundamentals of Data Structures in C”, 2nd Edition, Universities Press, 2014.
- Seymour Lipschutz, “Data Structures Schaum’s Outlines”, Revised 1st Edition, McGraw-Hill, 2014.
- https://www.youtube.com/watch?v=DFpWCl_49i0
- https://www.youtube.com/watch?v=x7t_-ULoAZM
- https://www.youtube.com/watch?v=I37kGX-nZEI
- https://www.youtube.com/watch?v=XuCbpw6Bj1U
- https://www.youtube.com/watch?v=R9PTBwOzceo
- https://www.youtube.com/watch?v=qH6yxkw0u78
- https://archive.nptel.ac.in/courses/106/105/106105085/
- https://onlinecourses.swayam2.ac.in/cec19_cs04/preview

---

# SUBJECT 8: FUNDAMENTALS OF OPERATING SYSTEMS

- Course Code: BCS654B
- Semester: 6
- Course Type: Theory

## Course objectives

- To demonstrate the need and different types of OS.
- To discuss suitable techniques for management of different resources.
- To analyse different memory, storage, and file system management strategies.

## Module 1: Module-1

1. **Introduction:** What operating systems do; Computer System organization; Computer System Organization; Computer System architecture; Operating System operations; Resource Management.
2. **Operating System Structures:** Operating System Servies; User and Operating System interface; System calls; Application Program Interface; Types of system calls.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 1: 1.1, 1.2, 1.3,1.4, 1.5
- Chapter 2: 2.1, 2.2 (2.2.1, 2.2.2), 2.3 (2.3.2, 2.3.3)

## Module 2: Module-2

1. **Process Management:** Process concept; Process scheduling; Operations on processes; Interprocess Communication.
2. **Multi-threaded Programming:** Overview; Multithreading models; Thread Libraries.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 3: 3.1-3.4, Chapter 4: 4.1, 4.3 5, 4.4

## Module 3: Module-3

1. **CPU Scheduling:** Basic Concepts; Scheduling criteria; Scheduling algorithms; Thread Scheduling.
2. **Process Synchronization:** Synchronization: The critical section problem; Peterson’s solution; Semaphores; Classical problems of synchronization.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 5: 5.1, 5.2,5.3.1, 5.3.2, 5.3.3, 5.3.4, 5.4
- Chapter 6: 6.1, 6.2.,6.3, 6.6

## Module 4: Module-4

1. **Deadlocks:** System model; Deadlock characterization; Methods for handling deadlocks; Deadlock prevention; Deadlock avoidance; Deadlock detection and recovery from deadlock.
2. **Memory Management:** Background; Contiguous memory allocation; Paging; Structure of page table.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 8: 8.1-8.8
- Textbook 1: Chapter 9: 9.1-9.4 (9.4.1, 9.4.2)

## Module 5: Module-5

1. **Virtual Memory Management:** Background; Demand paging; Copy-on-write; Page replacement.
2. **File System Interface:** File concept; Access methods; Directory Structure; Protection.
3. **File System Implementation:** File System Structure; File System Operations.
4. **File System Internals:** File Systems; File System Mounting; Partition and Mounting; File sharing.

**Prescribed Textbook/Sections:**

- Textbook 1: Chapter 10: 10.1-10.3, 10.4 (10.4.1, 10.4.2, 10.4.4.)
- Chapter 13: 13.1, 13.2, 13.3 (13.3.1, 13.3.2, 13.3.3), 13.4 (13.4.1, 13.4.2)
- Chapter 15: 15.1-15.4

**Course outcomes:**

1. Explain the fundamentals of operating systems.
2. Apply appropriate CPU scheduling algorithm for the given scenarios.
3. Analyse the various techniques for process synchronization and deadlock handling.
4. Apply the various techniques for memory management.
5. Analyse the importance of File System Mounting and File Sharing.

**Activity-Based / Practical-Based Learning:**

- Students are expected to prepare animated PPT to illustrate the different types of Process Scheduling and Paging. (10 Marks)
- Students are required to prepare detailed case study report on Deadlocks OR Students can illustrate deadlock using any programming language (15 Marks)

**Suggested Learning Resources:**

- Abraham Silberschatz, Peter Baer Galvin, Greg Gagne, *Operating System Principles*, 10th edition, Wiley-India, 2015
- Ann McHoes Ida M Fylnn, *Understanding Operating System*, Cengage Learning, 6th Edition, 2010
- D.M Dhamdhere, *Operating Systems: A Concept Based Approach* 3rd Ed, McGraw-Hill, 2013
- P.C.P. Bhatt, *An Introduction to Operating Systems: Concepts and Practice* 4th Edition, PHI(EEE), 2014.
- William Stallings *Operating Systems: Internals and Design Principles*, 6th Edition, Pearson, 2008
- Akshay Kulkarni, Adarsha Shivananda, “Natural Language Processing Recipes - Unlocking Text Data with Machine Learning and Deep Learning using Python”, Apress, 2019.
- T V Geetha, “Understanding Natural Language Processing – Machine Learning and Deep Learning Perspectives”, Pearson, 2024.
- Gerald J. Kowalski and Mark.T. Maybury, “Information Storage and Retrieval systems”, Kluwer Academic Publishers.
- https://archive.nptel.ac.in/courses/106/105/106105214/
- https://archive.nptel.ac.in/courses/106/102/106102132/

---
# SUBJECT 9: MOBILE APPLICATION DEVELOPMENT

- Course Code: BIS654C
- Semester: 6
- Course Type: Theory

## Course objectives

- Create, test and debug Android application by setting up Android development environment.
- Implement adaptive, responsive user interfaces that work across a wide range of devices.
- Infer long running tasks and background work in Android applications.
- Demonstrate methods in storing, sharing and retrieving data in Android applications.
- Analyze performance of android applications.
- Describe the steps involved in publishing Android application to share with the world.

## Module 1: Module-1

1. **Introduction to Android OS:** Android Description – Open Handset Alliance – Android; Ecosystem; Android versions; Android Activity; Features of Android; Android Architecture Stack Linux Kernel.
2. **Configuration of Android Environment:** Operating System; Java JDK; Android SDK; Android Development Tools (ADT); Android Virtual Devices (AVDs); Emulators; Dalvik Virtual Machine; Differences between JVM and DVM; Steps to Install and Configure Eclipse and SDK.

**Prescribed Textbook/Sections:**

- (Chapters 1 & 2)

## Module 2: Module-2

1. **Create the first android application:** Directory Structure.
2. **Android User Interface:** Understanding the Components of a screen; Linear Layout; Absolute Layout; Frame Layout; Relative Layout; Table Layout.

**Prescribed Textbook/Sections:**

- (Chapters 3 & 4)

## Module 3: Module-3

1. **Designing User Interface with View:** Text View; Button; Image Button; Edit Text; Check Box; Toggle Button; Radio Button and Radio Group; Progress Bar; Auto complete Text View; Spinner; List View; Grid View; Image View; Scroll View; Custom Toast; Alert; Time and Date Picker.

**Prescribed Textbook/Sections:**

- (Chapter 5)

## Module 4: Module-4

1. **Activity:** Introduction; Intent; Intent filter; Activity life cycle; Broadcast life cycle Service.
2. **Multimedia:** Android System Architecture; Play Audio and Video; Text to Speech.

**Prescribed Textbook/Sections:**

- (Chapters 6 & 7)

## Module 5: Module-5

1. **SQLite Database in Android:** SQLite Database; Creation and Connection of the database; Transactions.
2. **Case Study:** SMS Telephony and Location Based Services.

**Prescribed Textbook/Sections:**

- (Chapters 8, 9, & 10)

**Course outcomes:**

1. Explain Mobile Application Ecosystem like concepts, architecture, and lifecycle of mobile applications on Android.
2. Identify the key components of mobile application frameworks and development tools.
3. Apply design principles to create intuitive and responsive user interfaces using appropriate UI/UX tools.
4. Develop Functional Mobile Applications -Integrate core functionalities such as layouts, event handling, navigation, and multimedia support into applications.
5. Implement local data storage mechanisms (SQLite, Shared Preferences) and external databases (Firebase, APIs) for mobile applications.

**Activity-Based / Practical-Based Learning:**

- Programming exercises, fostering the practical application of theoretical concepts. [ 25 marks]

**Suggested Learning Resources:**

- TEXT BOOK 1. Prasanna Kumar Dixit, "Android", Vikas Publishing House Private Ltd., Noida, 2014.
- Reto Meier and Wrox Wiley, “Professional Android 4 Application Development”, 2012.
- ZiguradMednieks, LaridDornin, G.BlakeMeike, Masumi Nakamura, “Programming Andriod”, O’Reilly,2013.
- Robert Green, Mario Zechner, “Beginning Android 4 Games Development”, Apress Media LLC, New York, 2011
- .https://www.geeksforgeeks.org/android-tutorial/
- https://developer.android.com/
- https://www.tutorialspoint.com/android
- https://www.w3schools.blog/android-tutorial

---

# SUBJECT 10: INTRODUCTION TO ARTIFICIAL INTELLIGENCE

- Course Code: BAI654D
- Semester: 6
- Course Type: Theory

## Course objectives

- To understand the primitives of AI.
- To familiarize Knowledge Representation Issues.
- To understand fundamentals of Statistical Reasoning, Natural Language Processing.

## Module 1: Module-1

1. What is artificial intelligence?
2. Problems, Problem Spaces, and search.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 1, 2

## Module 2: Module-2

1. Knowledge Representation Issues.
2. Using Predicate Logic.
3. representing knowledge using Rules.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 4, 5 and 6.

## Module 3: Module-3

1. Symbolic Reasoning under Uncertainty.
2. Statistical reasoning.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 7, 8

## Module 4: Module-4

1. Game Playing.
2. Natural Language Processing.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 12 and 15

## Module 5: Module-5

1. Learning.
2. Expert Systems.

**Prescribed Textbook/Sections:**

- Text Book 1: Ch 17 and 20

**Course outcomes:**

1. Identify the problems where the adaptation of AI has significant impact.
2. Analyse the different approaches of Knowledge Representation.
3. Explain Symbolic Reasoning under Uncertainty and Statistical reasoning.
4. Derive the importance of different types of Learning Techniques.
5. Explain Natural Language Processing and Expert System.

**Activity-Based / Practical-Based Learning:**

- Apply NLP steps for any given real time scenario. Students are expected to document different NLP steps and their output for the given scenario. Students can use python or any programming language of their choice. (10 Marks)
- Students are expected to identify different case studies/scenarios where expert systems can be adopted. Students need to prepare a report on any one case study. (15 marks)

**Suggested Learning Resources:**

- E. Rich, K. Knight & S. B. Nair, *Artificial Intelligence*, 3rd Edition, McGraw Hill.,2009
- Stuart Rusell, Peter Norving, *Artificial Intelligence: A Modern Approach*, 2nd Edition, Pearson Education
- Dan W. Patterson, *Introduction to Artificial Intelligence and Expert Systems*, 1st Edition,Prentice Hal of India, 2015
- G. Luger, *Artificial Intelligence: Structures and Strategies for complex problem Solving*, 4th Edition, Pearson Education, 2002.
- N.P. Padhy “Artificial Intelligence and Intelligent Systems”, Oxford University Press, 2015
- https://nptel.ac.in/courses/106102220
- https://nptel.ac.in/courses/106105077
- https://archive.nptel.ac.in/courses/106/105/106105158/
- https://archive.nptel.ac.in/courses/106/106/106106140/

---

# SUBJECT 11: Machine Learning lab

- Course Code: BCSL606
- Semester: 6
- Course Type: Practical

## Course objectives

- To become familiar with data and visualize univariate, bivariate, and multivariate data using statistical techniques and dimensionality reduction.
- To understand various machine learning algorithms such as similarity-based learning, regression, decision trees, and clustering.
- To familiarize with learning theories, probability-based models and developing the skills required for decision-making in dynamic environments.

## Practical Experiments

### Experiment 1

Develop a program to create histograms for all numerical features and analyze the distribution of each feature. Generate box plots for all numerical features and identify any outliers. Use California Housing dataset.

**Book reference:** Book 1: Chapter 2

### Experiment 2

Develop a program to Compute the correlation matrix to understand the relationships between pairs of features. Visualize the correlation matrix using a heatmap to know which variables have strong positive/negative correlations. Create a pair plot to visualize pairwise relationships between features. Use California Housing dataset.

**Book reference:** Book 1: Chapter 2

### Experiment 3

Develop a program to implement Principal Component Analysis (PCA) for reducing the dimensionality of the Iris dataset from 4 features to 2.

**Book reference:** Book 1: Chapter 2

### Experiment 4

For a given set of training data examples stored in a .CSV file, implement and demonstrate the Find-S algorithm to output a description of the set of all hypotheses consistent with the training examples.

**Book reference:** Book 1: Chapter 3

### Experiment 5

Develop a program to implement k-Nearest Neighbour algorithm to classify the randomly generated 100 values of x in the range of [0,1]. Perform the following based on dataset generated.

a. Label the first 50 points {x1,……,x50} as follows: if (xi ≤ 0.5), then xi ∊ Class1, else xi ∊ Class1
b. Classify the remaining points, x51,……,x100 using KNN. Perform this for k=1,2,3,4,5,20,30

**Book reference:** Book 2: Chapter – 2

### Experiment 6

Implement the non-parametric Locally Weighted Regression algorithm in order to fit data points. Select appropriate data set for your experiment and draw graphs.

**Book reference:** Book 1: Chapter – 4

### Experiment 7

Develop a program to demonstrate the working of Linear Regression and Polynomial Regression. Use Boston Housing Dataset for Linear Regression and Auto MPG Dataset (for vehicle fuel efficiency prediction) for Polynomial Regression.

**Book reference:** Book 1: Chapter – 5

### Experiment 8

Develop a program to demonstrate the working of the decision tree algorithm. Use Breast Cancer Data set for building the decision tree and apply this knowledge to classify a new sample.

**Book reference:** Book 2: Chapter – 3

### Experiment 9

Develop a program to implement the Naive Bayesian classifier considering Olivetti Face Data set for training. Compute the accuracy of the classifier, considering a few test data sets.

**Book reference:** Book 2: Chapter – 4

### Experiment 10

Develop a program to implement k-means clustering using Wisconsin Breast Cancer data set and visualize the clustering result.

**Book reference:** Book 2: Chapter – 4

**Course outcomes:**

- Illustrate the principles of multivariate data and apply dimensionality reduction techniques.
- Demonstrate similarity-based learning methods and perform regression analysis.
- Develop decision trees for classification and regression problems, and Bayesian models for probabilistic learning.
- Implement the clustering algorithms to share computing resources.

**Suggested Learning Resources:**

- S Sridhar and M Vijayalakshmi, “Machine Learning”, Oxford University Press, 2021.
- M N Murty and Ananthanarayana V S, “Machine Learning: Theory and Practice”, Universities Press (India) Pvt. Limited, 2024.
- https://www.drssridhar.com/?page_id=1053
- https://www.universitiespress.com/resources?id=9789393330697
- https://onlinecourses.nptel.ac.in/noc23_cs18/preview

---
# SUBJECT 12: TOSCA – Automated Software testing

- Course Code: BIS657A
- Semester: VI
- Course Type: Practical

## Course Objectives

- To introduce the features, components, and benefits of the Tosca platform.
- To understand the Test case design, Test execution and Test data management.
- To learn the concepts of Test automation.
- To understand the Test scenario development.

## Practical Experiments

### Experiment 1

Installation of Tosca: Installation and Setup, Tosca Commander, Tosca Executor, Tosca XScan (Tosca Wizard) and Test Repository.

### Experiment 2

Functional acceptance testing: Tosca to perform functional acceptance tests for web applications (Hint: Web Application of your choice).

### Experiment 3

Scanning and creating a module: Create a basic test case and Object Identification methods – By properties, By Anchor, By image, By Index.

### Experiment 4

Buffer Operations: Setting buffer, Deleting buffer, Partial buffer, Expression evaluator and Process Operations.

### Experiment 5

Window Operations: Send Keys, Window Operations using MATH operation to perform calculations, such as finding the minimum or rounding a value.

### Experiment 6

Record and Playback: Enable recording in the Execution Recorder settings, record your interactions with the application, Edit the recorded steps and Play back the recording.

### Experiment 7

Designing Testcases: Data creation in Test Case design and Conversion of Mapping and Templates.

### Experiment 8

Dynamic objects:

a. Creates dynamic lists when Module Attributes are added for the first time.
b. To convert a static list into a dynamic list, delete all static Module Attributes.

### Experiment 9

Synchronization: Wait On, Default Settings, Static Wait, Timeout, TBox Wait and SfWaitForBusyIndicator.

### Experiment 10

Reusable Test Step block: Create a Reusable TestStepBlock and Creating and Using Libraries.

### Experiment 11

Conditional statements: create conditional statements in Tosca to run test steps.

### Experiment 12

Practical Exercise and Wrap-Up: Build Test suit with suitable application and complete end to end automation process, Discussion on Best Practices and Q&A.

**Course outcomes:**

1. Explain of Tosca's architecture, key features and fundamentals of the Tosca automation tool.
2. Develop test scenarios that can be run automatically.
3. Construct test cases and modules in the Tosca automation tool.
4. Design Test Suits and run tests in different browsers.

---

# SUBJECT 13: Generative AI

- Course Code: BAIL657C
- Semester: 6
- Course Type: Practical

## Course objectives

- Understand the principles and concepts behind generative AI models.
- Explain the knowledge gained to implement generative models using Prompt design frameworks.
- Apply various Generative AI applications for increasing productivity.
- Develop Large Language Model-based Apps.

## Practical Experiments

### Experiment 1

Explore pre-trained word vectors. Explore word relationships using vector arithmetic. Perform arithmetic operations and analyze results.

### Experiment 2

Use dimensionality reduction (e.g., PCA or t-SNE) to visualize word embeddings for Q 1. Select 10 words from a specific domain (e.g., sports, technology) and visualize their embeddings. Analyze clusters and relationships. Generate contextually rich outputs using embeddings. Write a program to generate 5 semantically similar words for a given input.

### Experiment 3

Train a custom Word2Vec model on a small dataset. Train embeddings on a domain-specific corpus (e.g., legal, medical) and analyze how embeddings capture domain-specific semantics.

### Experiment 4

Use word embeddings to improve prompts for Generative AI model. Retrieve similar words using word embeddings. Use the similar words to enrich a GenAI prompt. Use the AI model to generate responses for the original and enriched prompts. Compare the outputs in terms of detail and relevance.

### Experiment 5

Use word embeddings to create meaningful sentences for creative tasks. Retrieve similar words for a seed word. Create a sentence or story using these words as a starting point. Write a program that:

1. Takes a seed word.
2. Generates similar words.
3. Constructs a short paragraph using these words.

### Experiment 6

Use a pre-trained Hugging Face model to analyze sentiment in text. Assume a real-world application, Load the sentiment analysis pipeline. Analyze the sentiment by giving sentences to input.

### Experiment 7

Summarize long texts using a pre-trained summarization model using Hugging face model. Load the summarization pipeline. Take a passage as input and obtain the summarized text.

### Experiment 8

Install langchain, cohere (for key), langchain-community. Get the api key (By logging into Cohere and obtaining the cohere key). Load a text document from your google drive. Create a prompt template to display the output in a particular manner.

### Experiment 9

Take the Institution name as input. Use Pydantic to define the schema for the desired output and create a custom output parser. Invoke the Chain and Fetch Results. Extract the below Institution related details from Wikipedia:

1. The founder of the Institution.
2. When it was founded.
3. The current branches in the institution.
4. How many employees are working in it.
5. A brief 4-line summary of the institution.

### Experiment 10

Build a chatbot for the Indian Penal Code. We'll start by downloading the official Indian Penal Code document, and then we'll create a chatbot that can interact with it. Users will be able to ask questions about the Indian Penal Code and have a conversation with it.

**Course outcomes:**

- Develop the ability to explore and analyze word embeddings, perform vector arithmetic to investigate word relationships, visualize embeddings using dimensionality reduction techniques.
- Apply prompt engineering skills to real-world scenarios, such as information retrieval, text generation.
- Utilize pre-trained Hugging Face models for real-world applications, including sentiment analysis and text summarization.
- Apply different architectures used in large language models, such as transformers, and understand their advantages and limitations.

**Suggested Learning Resources:**

- *Modern Generative AI with ChatGPT and OpenAI Models: Leverage the Capabilities of OpenAI's LLM for Productivity and Innovation with GPT3 and GPT4*, by Valentina Alto, Packt Publishing Ltd, 2023.
- *Generative AI for Cloud Solutions: Architect modern AI LLMs in secure, scalable, and ethical cloud environments*, by Paul Singh, Anurag Karuparti, Packt Publishing Ltd, 2024.
- https://www.w3schools.com/gen_ai/index.php
- https://youtu.be/eTPiL3DF27U
- https://youtu.be/je6AlVeGOV0
- https://youtu.be/RLVqsA8ns6k
- https://youtu.be/0SAKM7wiC-A
- https://youtu.be/28_9xMyrdjg
- https://youtu.be/8iuiz-c-EBw
- https://youtu.be/7oQ8VtEKcgE
- https://youtu.be/seXp0VWWZV0

---

# SUBJECT 14: DEVOPS

- Course Code: BCSL657D
- Semester: 6
- Course Type: Practical

## Course objectives

- To introduce DevOps terminology, definition & concepts.
- To understand the different Version control tools like Git, Mercurial.
- To understand the concepts of Continuous Integration/ Continuous Testing/ Continuous Deployment).
- To understand Configuration management using Ansible.
- Illustrate the benefits and drive the adoption of cloud-based Devops tools to solve real world problems.

## Practical Experiments

### Experiment 1

Introduction to Maven and Gradle: Overview of Build Automation Tools, Key Differences Between Maven and Gradle, Installation and Setup.

### Experiment 2

Working with Maven: Creating a Maven Project, Understanding the POM File, Dependency Management and Plugins.

### Experiment 3

Working with Gradle: Setting Up a Gradle Project, Understanding Build Scripts (Groovy and Kotlin DSL), Dependency Management and Task Automation.

### Experiment 4

Practical Exercise: Build and Run a Java Application with Maven, Migrate the Same Application to Gradle.

### Experiment 5

Introduction to Jenkins: What is Jenkins?, Installing Jenkins on Local or Cloud Environment, Configuring Jenkins for First Use.

### Experiment 6

Continuous Integration with Jenkins: Setting Up a CI Pipeline, Integrating Jenkins with Maven/Gradle, Running Automated Builds and Tests.

### Experiment 7

Configuration Management with Ansible: Basics of Ansible: Inventory, Playbooks, and Modules, Automating Server Configurations with Playbooks, Hands-On: Writing and Running a Basic Playbook.

### Experiment 8

Practical Exercise: Set Up a Jenkins CI Pipeline for a Maven Project, Use Ansible to Deploy Artifacts Generated by Jenkins.

### Experiment 9

Introduction to Azure DevOps: Overview of Azure DevOps Services, Setting Up an Azure DevOps Account and Project.

### Experiment 10

Creating Build Pipelines: Building a Maven/Gradle Project with Azure Pipelines, Integrating Code Repositories (e.g., GitHub, Azure Repos), Running Unit Tests and Generating Reports.

### Experiment 11

Creating Release Pipelines: Deploying Applications to Azure App Services, Managing Secrets and Configuration with Azure Key Vault, Hands-On: Continuous Deployment with Azure Pipelines.

### Experiment 12

Practical Exercise and Wrap-Up: Build and Deploy a Complete DevOps Pipeline, Discussion on Best Practices and Q&A.

**Course outcomes:**

- Demonstrate different actions performed through Version control tools like Git.
- Perform Continuous Integration and Continuous Testing and Continuous Deployment using Jenkins by building and automating test cases using Maven & Gradle.
- Experiment with configuration management using Ansible.
- Demonstrate Cloud-based DevOps tools using Azure DevOps.

**Suggested Learning Resources:**

- https://www.geeksforgeeks.org/devops-tutorial/
- https://www.javatpoint.com/devops
- https://www.youtube.com/watch?v=2N-59wUIPVI
- https://www.youtube.com/watch?v=87ZqwoFeO88

---

## Completeness Audit

- **Total pages:** 49.
- **Total courses identified:** 14.
- **Course names and codes:** BCS601 CLOUD COMPUTING; BCS602 MACHINE LEARNING; BCS613A Blockchain Technology; BCS613B COMPUTER VISION; BCS613C COMPILER DESIGN; BCS613D ADVANCED JAVA; BCS654A INTRODUCTION TO DATA STRUCTURES; BCS654B FUNDAMENTALS OF OPERATING SYSTEMS; BIS654C MOBILE APPLICATION DEVELOPMENT; BAI654D INTRODUCTION TO ARTIFICIAL INTELLIGENCE; BCSL606 Machine Learning lab; BIS657A TOSCA – Automated Software testing; BAIL657C Generative AI; BCSL657D DEVOPS.
- **Theory modules:** Five modules extracted for each of the 10 theory-bearing courses, including the integrated theory/practical IPCC course CLOUD COMPUTING (50 modules total).
- **Practical experiment counts:** CLOUD COMPUTING IPCC: 10 standard experiments plus 2 complex challenge labs; Machine Learning lab: 10 experiments; TOSCA: 12 experiments; Generative AI: 10 experiments; DEVOPS: 12 experiments. The listed practical courses total 54 standard experiment entries, plus 2 complex cloud labs.
- **Other assignments and activities:** Course projects, practical assignments, group scanner/parser development, Android programming exercises, OS case study/PPT work, AI/NLP activities, and virtualization installation activity are included under their courses.
- **Pages checked:** Pages 1–49 were text-extracted in sequential ranges and visually reviewed in two rendered contact sheets. The final page (49) was included.
- **Unreadable content:** No page appeared unreadable in the rendered review. Original irregularities and apparent source typos have been retained when they could be read; for example, Machine Learning Lab Experiment 5 labels both outcomes “Class1” in its source text.
- **Excluded content:** General teaching strategies and assessment-policy boilerplate are omitted. Academic objectives, outcomes, implementation notes, practical requirements, and learning resources are retained.
