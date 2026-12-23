Page image: https://arxiv.org/html/2602.03205v2/teaser.png

HUSKY: Humanoid Skateboarding System via Physics-Aware Whole-Body Control

 License: CC BY-NC-SA 4.0 

 arXiv:2602.03205v2 [cs.RO] 21 May 2026

# HUSKY: Humanoid Skateboarding System via Physics-Aware Whole-Body Control

 Jinrui Han<sup>1,2\*</sup> Dewei Wang<sup>1,3\*</sup> Chenyun Zhang<sup>1</sup> Xinzhe Liu<sup>1,4</sup> Ping Luo<sup>2</sup> Chenjia Bai<sup>1†</sup> Xuelong Li<sup>1†</sup> Affiliation: <sup>1</sup>Institute of Artificial Intelligence (TeleAI), China Telecom <sup>2</sup>The University of Hong Kong <sup>3</sup>University of Science and Technology of China <sup>4</sup>ShanghaiTech University <sup>$*$</sup>Equal contribution <sup>†</sup>Corresponding author Webpage: husky-humanoid.github.io Code: TeleHuman/humanoid_skateboarding 

###### Abstract

While current humanoid whole-body control frameworks predominantly rely on the static environment assumptions, addressing tasks characterized by high dynamism and complex interactions presents a formidable challenge. In this paper, we address humanoid skateboarding, a highly challenging task requiring stable dynamic maneuvering on an underactuated wheeled platform. This integrated system is governed by non-holonomic constraints and tightly coupled human-object interactions. Successfully executing this task requires simultaneous mastery of hybrid contact dynamics and robust balance control on a mechanically coupled, dynamically unstable skateboard. To overcome the aforementioned challenges, we propose HUSKY, a learning-based framework that integrates humanoid-skateboard system modeling and physics-aware whole-body control. We first model the coupling relationship between board tilt and truck steering angles, enabling a principled analysis of system dynamics. Building upon this, HUSKY leverages Adversarial Motion Priors (AMP) to learn human-like pushing motions and employs a physics-guided, heading-oriented strategy for lean-to-steer behaviors. Moreover, a trajectory-guided mechanism ensures smooth and stable transitions between pushing and steering. Experimental results on the Unitree G1 humanoid platform demonstrate that our framework enables stable and agile maneuvering on skateboards in real-world scenarios. More videos and code are available on our project page.

 

Fig. 1: Overview. (a) Our proposed framework HUSKY enables the humanoid robot to perform complete real-world skateboarding, including pushing, steering, and phase transitions. (b) Generalization to diverse outdoor scenarios and skateboards with consistent stability and control. (c) Reliable indoor skateboarding performance. (d) Lean-to-steer behaviors achieved by exploiting robot body tilt. (e) Robustness against external disturbances.

## I Introduction

Recent advancements in robotic hardware and control algorithms have enabled humanoid robots to perform a wide range of whole-body control tasks, including locomotion over complex terrains [28, 37, 20], dancing [11, 18, 41, 10], manipulation [4, 30, 31], and fall recovery [14, 15]. However, learning skateboarding skills for humanoid robots remains a highly challenging and largely unexplored problem. While existing approaches primarily focus on contact-rich whole-body control tasks [48, 43] and humanoid–object interaction scenarios [38, 39], humanoid skateboarding involves even more intricate contact dynamics and hybrid motion transitions. Furthermore, the shift from interacting with static objects to an underactuated wheeled platform challenges existing control frameworks, rendering them inadequate for stable humanoid skateboarding system.

Traditional model-based approaches typically leverage simplified dynamic models for trajectory generation and Model Predictive Control (MPC) to synthesize skateboarding maneuvers for legged robots [32, 33, 42]. While these classical methodologies can generate controlled motions, the high computational cost of solving high-dimensional, non-convex optimization problems often precludes the real-time responsiveness required for dynamic skateboarding. Moreover, simplified models are insufficient to capture the complex non-holonomic and underactuated dynamics inherent to skateboarding, resulting in limited robustness to unmodeled physical effects and environmental variations. Although agile skateboarding skills can be achieved in simulation [22], they overlook physical hardware constraints and the sim-to-real gap, making direct real-world deployment highly challenging.

Deep Reinforcement Learning (DRL) has recently emerged as a powerful alternative, leveraging large-scale parallel training to synthesize complex behaviors with minimal modeling assumptions and robust performance. Recent researches have demonstrated the effectiveness of RL in diverse tasks, from force-controlled interaction [49] and end-effector control [17] to quadrupedal skateboarding [19, 3] and humanoid roller skating [6], highlighting RL’s capacity to manage complex contact dynamics and stabilize high-speed, underactuated systems.

However, humanoid skateboarding introduces substantially greater challenges due to the emergence of a tightly coupled, highly underactuated system. While the humanoid’s high-dimensional state and action spaces already complicate whole-body control, this difficulty is compounded by the dynamic nature of the skateboard. The board’s motion, governed by intricate interactions between the wheels, ground, and the robot’s feet, creates a scenario where the robot must indirectly control its own moving support base. The inherent instability of this task becomes even more evident when compared to quadrupedal platforms. Unlike quadrupeds [19], humanoids possess significantly higher Degrees of Freedom (DoF) and an elevated Center of Mass (CoM), paired with a much smaller and more precarious support polygon. These physical constraints, combined with the need for complex leg reorientation and side-on steering maneuvers, result in highly nonlinear dynamics and severe sim-to-real discrepancies. Consequently, existing learning-based controllers that may succeed on simpler platforms struggle to maintain robust coordination here. Table I further highlights these unique structural and task-specific difficulties.

TABLE I: Comparison of Humanoid and Quadrupedal Skateboarding Tasks. 

| Term | Humanoid (G1) | Quadruped (Go1) [19] |
| --- | --- | --- |
| Degrees of Freedom | 23 | 12 |
| Contact Points | 1–2 | 2–4 |
| CoM Height | 0.6–0.8 $m$ | 0.2–0.3 $m$ |
| Support Polygon | 0.05–0.10 $m^{2}$ | 0.10–0.15 $m^{2}$ |
| Side-on Steering | $\checkmark$ | $\times$ |
| Leg Reorientation | $\checkmark$ | $\times$ |

In this paper, we propose HUSKY, a physics-aware whole-body controller for hu manoid sk ateboarding s y stem. HUSKY first explicitly analyzes the coupled humanoid–skateboard system and derives an equality constraint between board tilt and truck steering angles, enabling physics-informed policy learning. The skateboarding task is formulated as a hybrid dynamical system with discrete contact phases, capturing the distinct pushing and steering behaviors inherent to skateboard locomotion. Based on this modeling, we employ DRL to train the humanoid to acquire the essential skateboarding skills, including propulsion through pushing and directional control through steering. To enhance the robustness and naturalness of pushing behaviors, HUSKY leverages Adversarial Motion Priors (AMP) [27] to guide the policy toward human-like propulsion motions. Steering is achieved through a physics-aware strategy that exploits the intrinsic coupling between humanoid body lean and skateboard truck steering. To facilitate exploration across distinct phases and ensure smooth transitions, HUSKY integrates a trajectory planning mechanism that stabilizes transitions between pushing and steering, resulting in continuous and coordinated skateboarding behaviors.

Taken together, HUSKY enables the humanoid to achieve agile, stable skateboarding maneuvers, as validated in both simulation and real-world experiments. Our main contributions are summarized as follows:

- •

We model the humanoid skateboarding system by explicitly incorporating the tilt–steering constraint and formulate the skateboarding task as a hybrid dynamical system characterized by distinct contact phases.
- •

We develop a learning-based whole-body control framework that integrates AMP-based pushing, physics-guided steering, and trajectory planning for phase transitions.
- •

We validate HUSKY in both simulation and real-world experiments, demonstrating agile, stable, and human-like humanoid skateboarding maneuvers.

## II Related Work

### II-A Learning-based Humanoid Whole-Body Control

Recent advances in learning-based humanoid whole-body control have enabled robots to tackle complex control tasks, leveraging state-of-the-art algorithms and high-fidelity simulators [45, 23, 21]. Existing research primarily focuses on locomotion [28, 7], motion tracking [26, 11], and teleoperation [12, 46, 47]. These approaches have achieved robust blind locomotion over uneven terrains [8, 40], highly dynamic motion tracking [41, 10], agile parkour [50], and complex manipulation tasks [5]. To enhance environmental perception and reactive capabilities, many studies have incorporated exteroceptive sensors such as LiDAR and depth cameras, enabling more sophisticated terrain traversal [37, 20, 1] and object interaction [38, 39, 49]. Our work further investigates the task of humanoid skateboarding, which demands significantly higher levels of control agility and whole-body coordination.

### II-B Legged Robots on Dynamic Platforms

The interaction between legged robots and dynamic platforms poses significant challenges. Model-based approaches have enabled quadrupedal robots to perform skateboarding through offline trajectory optimization [42]. Learning-based methods further allow quadrupeds to acquire more robust skateboarding skills, including mounting [3] and maneuvering the board [19]. By simulating dynamic platform motion in virtual environments, Huang et al. [13] demonstrated effective balance control across a variety of unstable surfaces.

Humanoid skateboarding, however, remains especially demanding for model-based frameworks [33, 32, 22], as it requires agile, real-time control and highly accurate physical modeling [36, 16]. In contrast, while RL has shown great potential for enabling robust and dexterous humanoid behaviors in other domains [2, 9], its application to skateboarding remains largely unexplored. Our framework leverages these capabilities to realize learning-based agile skateboarding skills on a humanoid robot in the real world.

## III Humanoid-Skateboard System

### III-A System Modeling

We consider a humanoid robot interacting with a fully passive articulated skateboard via foot contacts, with all actuation provided by the humanoid. As illustrated in Fig. 2, the skateboard comprises three main components: the deck, trucks, and wheels. The deck supports the humanoid’s weight and transmits forces to the trucks, which connect the deck to the wheels. In real skateboards, the trucks use a kingpin-based suspension with elastic bushings, which converts deck tilting into truck steering while providing force damping. While directly modeling the full suspension in simulation is challenging due to its structural complexity and compliance. Therefore, we adopt a simplified kinematic model that preserves the key lean-to-steer behavior while remaining tractable for control and simulation.

Fig. 2: Skateboard Model. We analyze the skateboard kinematic structure and derive the coupling relationships among the board tilt, truck steering, and rake angles, which form the basis of the lean-to-steer behavior. 

Under this formulation, wheel–ground contacts are modeled as non-holonomic rolling constraints that restrict lateral slip. Instead of explicitly resolving the constraint forces, we exploit the truck geometry to relate the board tilt angle $\gamma$ to the rotation of the truck axes. Due to the mechanical structure of the trucks, tilting the board by $\gamma$ induces a coordinated rotation of the truck axes, resulting in a kinematic coupling [36] described by:

$\tan\sigma=\tan\lambda\,\sin\gamma,$

(1)

where $\lambda$ is the constant rake angle of the skateboard, and $\sigma$ is the resulting truck steering angle. Intuitively, this implies that the truck steering angle is determined by the board tilt angle, with larger tilts producing greater steering deflections. Detailed derivation is provided in Appendix A.

This abstraction directly links board tilt to truck steering, capturing the essential equality constraint of humanoid-driven maneuvers while avoiding unnecessary mechanical redundancies. The resulting model is both computationally efficient and physically representative, providing a tractable foundation for subsequent control and learning of humanoid skateboarding.

### III-B Humanoid Skateboarding Task

We formulate humanoid skateboarding as a hybrid control task, comprising two periodically recurring phases, pushing and steering, which arise from discrete changes in the system’s contact topology. Each phase is governed by distinct dynamics and control objectives. The framework is shown in Fig. 3.

During the pushing phase (Section IV-B), one foot of the humanoid maintains contact with the skateboard to stabilize the body, while the other intermittently contacts the ground to generate propulsion. Forward motion is produced by tangential ground reaction forces at the pushing foot, whereas the supporting foot ensures balance on the moving board.

In the steering phase (Section IV-C), both feet of the humanoid remain on the skateboard, producing a passive gliding motion. Steering is achieved by modulating the board tilt through body leaning, which induces truck rotation and allows the humanoid to follow a desired heading.

While transitions between pushing and steering are challenging due to the distinct dynamics and control objectives of each phase. In Section IV-D, we describe strategies to explicitly bridge these phases, enabling smooth and stable phase transitions during humanoid skateboarding.

## IV Method

Fig. 3: Framework of HUSKY. (a) We first analyze and model the humanoid–skateboard system, deriving a physics-inspired lean-to-steer coupling mechanism. Due to the distinct contact dynamics and control objectives across skateboarding phases, we adopt a phase-wise learning strategy. (b) The learning-based whole-body control framework integrates an AMP-based pushing style for active forward propulsion, a steering strategy guided by kinematics-aware tilt references, and a trajectory-guided transition mechanism to enable stable switching between pushing and steering phases.

### IV-A Problem Formulation

In this work, we adopt the Unitree G1 humanoid robot [35] with 23 controllable degrees of freedom (DoF), excluding the three DoFs of each wrist. We formulate the humanoid skateboarding task as a RL problem, in which the agent interacts with the environment through a policy $\pi$ to maximize cumulative reward. At each timestep $t$, the policy receives the state $\bm{s}_{t}$ and outputs an action $\bm{a}_{t}\in\mathbb{R}^{23}$, which is subsequently mapped to motor torques via a PD controller. This defines the policy as $\pi(\bm{a}_{t}|\bm{s}_{t})$. The environment dynamics $p(\bm{s}_{t+1}|\bm{s}_{t},\bm{a}_{t})$ determine the next state, while a dense reward $r(\bm{s}_{t},\bm{a}_{t})$ evaluates skateboarding performance while providing regularization. The agent aims to maximize the expected return $J=\mathbb{E}\Big[\sum_{t=0}^{T-1}\beta^{t}r_{t}\Big]$, where $\beta$ denotes the discount factor.

We utilize an asymmetric actor–critic framework for policy training, where the actor observes only proprioceptive information, while the critic has access to additional privileged information. At each timestep $t$, the policy state $\bm{s}_{t}$ consists of a short history of proprioceptive states $\bm{o}^{\text{prop}}_{t-4:t}$, where each proprioceptive state $\bm{o}^{\text{prop}}_{t}\in\mathbb{R}^{78}$ is defined as

$\bm{o}^{\text{prop}}_{t}=[\bm{c}_{t},\bm{\omega}_{t},\bm{g}_{t},\bm{\theta}_{t},\dot{\bm{\theta}}_{t},\bm{a}_{t-1},\Phi],$

(2)

where $\bm{c}_{t}=[v_{cmd},\psi]\in\mathbb{R}^{2}$ contains the desired skateboard forward velocity $v_{cmd}$ and heading target $\psi$, $\bm{\omega}_{t}\in\mathbb{R}^{3}$ is the base angular velocity, $\bm{g}_{t}\in\mathbb{R}^{3}$ is the base projected gravity, $\bm{\theta}_{t}\in\mathbb{R}^{23}$ and $\dot{\bm{\theta}}_{t}\in\mathbb{R}^{23}$ are the joint angles and velocities, and $\bm{a}_{t-1}\in\mathbb{R}^{23}$ is the previous action. The phase cycle is represented by a normalized variable $\Phi=(t\bmod H)/H\in[0,1)$, where $H$ is the cycle duration. This periodic variable governs transitions between pushing and steering phases, serving as a temporal reference for the policy.

To expose the skateboard state to the critic during training, we define the privileged observation $\bm{o}^{\text{priv}}_{t}$ as

$\bm{o}^{\text{priv}}_{t}=[\bm{v}_{t},\bm{p}^{b}_{t},\bm{r}^{b}_{t},\bm{v}^{b}_{t},\bm{\omega}^{b}_{t},\bm{\theta}^{{b}}_{t},\bm{f}^{g}_{t},\bm{f}^{b}_{t}],$

(3)

where $\bm{v}_{t}\in\mathbb{R}^{3}$ denotes the robot base linear velocity, $\bm{p}^{b}_{t}\in\mathbb{R}^{3}$, $\bm{r}^{b}_{t}\in\mathbb{R}^{6}$, $\bm{v}^{b}_{t}\in\mathbb{R}^{3}$ and $\bm{\omega}^{b}_{t}\in\mathbb{R}^{3}$ represent the skateboard base position, orientation, linear velocity and angular velocity in the robot’s frame, respectively. $\bm{\theta}^{{b}}_{t}\in\mathbb{R}^{3}$ is the skateboard’s tilt and truck joint angles, while $\bm{f}^{{g}}_{t}\in\mathbb{R}^{6}$ and $\bm{f}^{{b}}_{t}\in\mathbb{R}^{6}$ represent the humanoid’s feet contact forces with ground and skateboard, respectively. To guide the humanoid toward the desired behaviors in each phase, we detail phase-specific reward functions in Appendix C. The overall reward is formulated as:

$r_{t}=\mathbb{I}^{\text{push}}\cdot r_{t}^{\text{push}}+\mathbb{I}^{\text{steer}}\cdot r_{t}^{\text{steer}}+\mathbb{I}^{\text{trans}}\cdot r_{t}^{\text{trans}}+r_{t}^{\text{reg}},$

(4)

where $\mathbb{I}^{\text{push}}$, $\mathbb{I}^{\text{steer}}$, and $\mathbb{I}^{\text{trans}}$ are binary indicators denoting the current contact phase, and $r_{t}^{\text{reg}}$ is a global regularization term.

### IV-B Adversarial Motion Prior for Pushing Style

During the pushing phase, the primary objective is to achieve a target skateboard velocity $v_{cmd}$ by generating physically plausible propulsion through intermittent foot-ground contacts. Traditional reference-tracking methods enforce strict adherence to predefined joint trajectories [26], resulting in rigid behaviors that limit adaptation to varying environments and velocity demands. To encourage more natural and robust behaviors, we build on the AMP framework, which employs a discriminator $D_{\phi}$ to distinguish policy rollouts from reference human pushing motions.

The AMP observation is defined as the robot joint angles $\bm{o}_{t}^{\text{amp}}=\theta_{t}\in\mathbb{R}^{23}$. To provide the discriminator with temporal context, we construct a motion window $\tau_{t}=\{\bm{o}_{t-3}^{\text{amp}},\ldots,\bm{o}_{t+1}^{\text{amp}}\}$ spanning five timesteps. Reference transitions are sampled from a human motion dataset $\mathcal{M}$, while generated transitions are collected from the current policy rollouts $\mathcal{P}$.

The discriminator is trained to distinguish between expert and agent motions using a least-squares loss, augmented with a gradient penalty to promote training stability:

$\displaystyle\arg\max_{\phi}\ \ $

$\displaystyle\mathbb{E}_{\tau\sim\mathcal{M}}[(D_{\phi}(\tau)-1)^{2}]+\mathbb{E}_{\tau\sim\mathcal{P}}[(D_{\phi}(\tau)+1)^{2}]$

$\displaystyle+\frac{\alpha^{d}}{2}\mathbb{E}_{\tau\sim\mathcal{M}}[\|\nabla_{\phi}D_{\phi}(\tau)\|_{2}].$

(5)

The discriminator output $d=D_{\phi}(\tau_{t})$ is then mapped to a bounded style reward:

$r^{\text{style}}(s_{t})=\alpha\cdot\max\left(0,\ 1-\frac{1}{4}(d-1)^{2}\right),$

(6)

where $\alpha$ is a scaling coefficient. The total reward for the pushing phase combines task-specific and style components:

$r_{t}^{\text{push}}=r_{t}^{\text{task}}+r_{t}^{\text{style}}.$

(7)

Here, $r_{t}^{\text{task}}$ encourages accurate tracking of the commanded skateboard velocity, while $r_{t}^{\text{style}}$ guides the humanoid to exhibit human-like pushing behaviors.

### IV-C Kinematics-Guided Heading-Oriented Steering

In the steering phase, the humanoid receives a target heading command $\psi$ and leans its body to induce a board tilt $\gamma$, which, through the truck geometry coupling in Eq. (1), produces the corresponding truck steering angle $\sigma$ and achieves the desired turning behavior. To exploit this physical coupling, we provide the humanoid with a kinematics-guided reference specifying the desired board tilt angle for heading regulation.

Assuming a planar kinematic model of the skateboard, we adopt a bicycle-model approximation commonly used in vehicle dynamics [44], which captures the yaw motion of the skateboard while neglecting lateral slip and vertical dynamics. Under this formulation, the yaw rate $\dot{\psi}$ is given by:

$\dot{\psi}=\frac{v}{L}\tan\sigma,$

(8)

where $v$ is the forward velocity of the skateboard in its base frame, and $L$ is the wheelbase. Combining this with the lean-to-steer relationship in Eq. (1), we obtain

$\dot{\psi}=\frac{v}{L}\tan\lambda\,\sin\gamma,$

(9)

which links the board tilt angle $\gamma$ to the resulting yaw rate.

Given a desired heading change $\Delta\psi=\psi-\psi_{\text{board}}$ over a steering horizon $\Delta t$, where $\psi_{\text{board}}$ denotes the current heading of the skateboard, we assume a constant yaw rate $\dot{\psi}\approx\Delta\psi/\Delta t$ to achieve a smooth and gradual turn. Substituting this into Eq. (9) yields the kinematics-guided tilt reference:

$\gamma_{\text{ref}}=\arcsin\!\left(\frac{L\,\Delta\psi}{v\,\Delta t\,\tan\lambda}\right),$

(10)

where $\gamma_{\text{ref}}$ represents the desired board tilt angle that minimizes the heading error. To ensure numerical stability at low speeds or large desired turns, we clip $v$ to a minimum threshold and constrain $\gamma_{\text{ref}}$ within feasible lean limits.

We define a tilt reward to guide the policy toward this physically consistent lean:

$r_{\text{tilt}}=\exp\!\left(-\frac{\|\gamma-\gamma_{\text{ref}}\|^{2}}{\sigma_{\gamma}^{2}}\right),$

(11)

where $\sigma_{\gamma}$ sets the tolerance. This is combined with a heading-tracking reward $r_{\text{heading}}=\exp(-(\Delta\psi)^{2}/\sigma_{\psi}^{2})$, ensuring that the policy aligns the skateboard with the target direction while maintaining a physically feasible lean angle.

To further promote balance and stable foot placement during steering, two virtual markers are defined above the skateboard trucks. These markers indicate preferred feet contact locations, and the policy is encouraged to place the feet close to them, providing auxiliary guidance for the humanoid’s stance.

### IV-D Trajectory Planning for Phase Transition

Direct transitions between the pushing and steering phases are challenging due to differences in body poses, contact dynamics, and learning objectives. Policies trained without explicit transition guidance often fail to explore new contact phases, which can lead to convergence to local optima [48].

To address this problem, we introduce a trajectory-guided transition mechanism that explicitly bridges the pushing and steering phases by generating intermediate reference states. Specifically, we select a set of key bodies, denoted by $\mathcal{K}$, which capture the humanoid’s essential motion during phase transitions. The positions and orientations of these key bodies relative to the skateboard are then used to plan smooth and physically consistent transition trajectories.

At the end of the current phase, the humanoid’s key body poses $(\bm{p}^{\mathcal{K}}_{\text{end}},\bm{q}^{\mathcal{K}}_{\text{end}})$ are obtained online and serve as the initial condition for trajectory planning. Unlike predefined motions, these terminal poses vary across episodes and policies, resulting in a state-dependent transition problem.

For each phase, we also define a canonical stable pose $(\bm{p}^{\mathcal{K}}_{\text{ref}},\bm{q}^{\mathcal{K}}_{\text{ref}})$ relative to the skateboard frame, representing the nominal start configuration of the subsequent phase. The transition is therefore formulated as a trajectory connecting the online terminal pose of the current phase to the fixed reference pose of the next phase. For example, the end pose of the pushing phase is planned toward the steering phase reference pose, and vice versa.

For body translations, the planned Cartesian position at timestep $t$ is generated using an $n$-th order Bézier curve:

$\bm{p}^{\mathcal{K}}(t)=\sum_{i=0}^{n}\binom{n}{i}(1-s)^{\,n-i}s^{i}\,\bm{p}^{\mathcal{K}}_{i},\quad s=\frac{t-t_{0}}{t_{f}-t_{0}},$

(12)

where $\bm{p}^{\mathcal{K}}_{0}=\bm{p}^{\mathcal{K}}_{\text{end}}$ and $\bm{p}^{\mathcal{K}}_{n}=\bm{p}^{\mathcal{K}}_{\text{ref}}$ denote the initial and target positions, and $\{\bm{p}^{\mathcal{K}}_{i}\}_{i=1}^{n-1}$ are intermediate control points shaping the trajectory. Here, $t_{0}$ and $t_{f}$ are the start and end times of the transition.

Boy orientations are interpolated using spherical linear interpolation (slerp) between quaternions:

$\bm{q}^{\mathcal{K}}(t)=\frac{\sin((1-s)\Omega)}{\sin\Omega}\,\bm{q}^{\mathcal{K}}_{\text{end}}+\frac{\sin(s\,\Omega)}{\sin\Omega}\,\bm{q}^{\mathcal{K}}_{\text{ref}},$

(13)

where $s=\frac{t-t_{0}}{t_{f}-t_{0}}$ and $\Omega=\arccos(\langle\bm{q}^{\mathcal{K}}_{\text{end}},\bm{q}^{\mathcal{K}}_{\text{ref}}\rangle)$ is the angular distance between the quaternions. This ensures smooth and physically consistent orientation transitions while stepping onto or off the skateboard.

At each transitional timestep $t$, the policy receives a tracking reward that encourages it to follow the planned trajectories $(\bm{p}^{\mathcal{K}}(t),\bm{q}^{\mathcal{K}}(t))$. This trajectory-guided guidance shapes the exploration space, enabling reliable phase switching while retaining sufficient flexibility for the policy to adapt to dynamic interactions. By integrating trajectory-guided transitions with phase-specific learning objectives, the humanoid achieves stable and repeatable transitions between pushing and steering, facilitating consecutive skateboarding behaviors.

### IV-E Sim-to-Real Transfer

#### IV-E 1 Skateboard Physical Identification

To bridge the sim-to-real gap, we identify an equivalent PD model for the skateboard’s passive tilt dynamics (back view of Fig. 2) through a sequential analytical identification procedure based on its free-decay roll response [24]. Specifically, the skateboard is perturbed in roll and released, allowing the truck bushings and pivot friction to produce a naturally decaying oscillation. We first quantify energy dissipation by measuring two successive roll angle peaks, $\phi(t)$ and $\phi(t+T)$. The logarithmic decrement $\delta$ and the corresponding damping ratio $\zeta$ are computed as

$\delta=\ln\frac{\phi(t)}{\phi(t+T)},\quad\zeta=\frac{\delta}{\sqrt{4\pi^{2}+\delta^{2}}},$

(14)

where $T$ is the observed oscillation period. This damping ratio captures the intrinsic dissipative effects of the truck bushings and pivot interfaces. Given the identified $\zeta$, we estimate the equivalent torsional stiffness of the truck assembly by matching the observed roll oscillation frequency. The undamped natural frequency is computed as:

$\omega_{n}=\omega_{d}/\sqrt{1-\zeta^{2}},$

(15)

where $\omega_{d}=2\pi/T$ is the damped frequency. Approximating the skateboard’s roll inertia $I$ using a rigid cuboid model dominated by the deck geometry, the torsional stiffness is identified as $k=I\omega_{n}^{2}$, which represents the restorative torque generated by the bushings under roll deformation. Finally, the velocity-dependent damping coefficient is obtained as $d=2\zeta\sqrt{kI}$, modeling the dissipative torque arising from bushing hysteresis and pivot friction. Embedding the identified parameters $(k,d)$ into simulation yields a physically grounded tilt spring–damper model that faithfully reproduces the passive truck mechanics observed on the real skateboard.

#### IV-E 2 Domain Randomization

To further improve policy robustness and facilitate effective sim-to-real transfer, we employ domain randomization (DR) during training. The detailed configurations are provided in Table II.

TABLE II: Domain Randomization Parameters.

| DR terms | Range | Unit |
| --- | --- | --- |
| Robot Center of Mass | $\mathcal{U}(-2.5,\ 2.5)$ | $cm$ |
| Skateboard Center of Mass | $\mathcal{U}(-2.5,\ 2.5)$ | $cm$ |
| Default Root Position | $\mathcal{U}(-2.0,\ 2.0)$ | $cm$ |
| Default Joint Position | $\mathcal{U}(-0.01,\ 0.01)$ | $rad$ |
| Push Robot Base | $\mathcal{U}(-0.5,\ 0.5)$ | $m/s$ |
| Robot Body Friction | $\mathcal{U}(0.3,\ 1.6)$ | - |
| Skateboard Deck Friction | $\mathcal{U}(0.8,\ 2.0)$ | - |

## V Experiments

TABLE III: Simulation Results.

| Method | $E_{\text{succ}}\!\uparrow$ | $E_{\text{vel}}\!\downarrow$ | $E_{\text{yaw}}\!\downarrow$ | $E_{\text{smth}}\!\downarrow$ | $E_{\text{contact}}\!\downarrow$ |
| --- | --- | --- | --- | --- | --- |
| Ablation on Pushing Style | | | | | |
| HUSKY-Tracking-Based | $11.12\!\pm\!{3.86}$ | $0.435\!\pm\!{0.101}$ | ${0.568}\!\pm\!{0.092}$ | ${0.044}\!\pm\!{0.025}$ | ${0.015}\!\pm\!{0.010}$ |
| HUSKY-Gait-Based | $82.38\!\pm\!{7.25}$ | $0.102\!\pm\!{0.035}$ | ${0.302}\!\pm\!{0.041}$ | ${0.043}\!\pm\!{0.011}$ | ${0.130}\!\pm\!{0.072}$ |
| HUSKY (ours) | $\textbf{{100.00}}\!\pm\!{0.00}$ | $\textbf{{0.056}}\!\pm\!{0.013}$ | $\textbf{{0.208}}\!\pm\!{0.014}$ | $\textbf{0.033}\!\pm\!{0.005}$ | $\textbf{0.001}\!\pm\!{0.001}$ |
| Ablation on Steering Strategy | | | | | |
| HUSKY-w/o-Tilt Guidance | $96.72\!\pm\!{2.10}$ | $0.071\!\pm\!{0.010}$ | ${0.233}\!\pm\!{0.027}$ | $0.035\!\pm\!{0.017}$ | $0.002\!\pm\!{0.002}$ |
| HUSKY (ours) | $\textbf{{100.00}}\!\pm\!{0.00}$ | $\textbf{{0.056}}\!\pm\!{0.013}$ | $\textbf{{0.208}}\!\pm\!{0.014}$ | $\textbf{0.033}\!\pm\!{0.005}$ | $\textbf{0.001}\!\pm\!{0.001}$ |
| Ablation on Transition Mechanism | | | | | |
| HUSKY-AMP Transition | $85.12\!\pm\!{4.11}$ | $\textbf{0.053}\!\pm\!{0.025}$ | ${0.265}\!\pm\!{0.050}$ | $0.040\!\pm\!{0.007}$ | $0.394\!\pm\!{0.015}$ |
| HUSKY-Translation-only | ${89.55}\!\pm\!{2.30}$ | $0.064\!\pm\!{0.020}$ | ${0.294}\!\pm\!{0.075}$ | $0.039\!\pm\!{0.012}$ | $0.038\!\pm\!{0.012}$ |
| HUSKY-Mixed Initialization | ${86.03}\!\pm\!{1.70}$ | $0.067\!\pm\!{0.024}$ | ${0.278}\!\pm\!{0.092}$ | $0.037\!\pm\!{0.015}$ | $0.371\!\pm\!{0.025}$ |
| HUSKY (ours) | $\textbf{{100.00}}\!\pm\!{0.00}$ | $0.056\!\pm\!{0.013}$ | $\textbf{{0.208}}\!\pm\!{0.014}$ | $\textbf{0.033}\!\pm\!{0.005}$ | $\textbf{0.001}\!\pm\!{0.001}$ |

### V-A Experiment Setup

In simulation, we use a standard $80cm\times 20cm\times 12cm$ skateboard model, the coupling mechanism in Eq. (1) is embedded into the simulator as an equivalent constraint. The details of skateboard model are provided in Appendix B. All trainings and evaluations are implemented in mjlab [45], which integrates MuJoCo physics [34] with the IsaacLab API [23]. Humanoid skateboarding policies are trained using the PPO [29] algorithm across 4,096 parallel environments, with each episode lasting 20 seconds. For each experiment, we evaluate 1,000 rollout episodes in simulation and report results over five random seeds. Additional training details are given in Appendix D. In real-world experiments, the policy is deployed on a Unitree G1 humanoid robot at 50 Hz, with joint positions tracked by a 500 Hz PD controller.

#### V-A 1 Evaluation Metrics

We adopt the following metrics to evaluate the humanoid skateboarding performance:

- •

Task success rate ($E_{\text{succ}}$): Defined as the percentage of episodes completed without termination.
- •

Velocity tracking error ($E_{\text{vel}}$): Measured as the mean absolute error between the commanded velocity $v_{\text{cmd}}$ and the actual skateboard forward velocity $v_{\text{board}}$ during the pushing phase: $E_{\text{vel}}=\mathbb{E}\left[\left|v_{\text{cmd}}-v_{\text{board}}\right|\right]$.
- •

Heading tracking error ($E_{\text{yaw}}$): Quantifies the accuracy of heading control during steering phase using the heading error: $E_{\text{yaw}}=\mathbb{E}\left[\left|\psi-\psi_{\text{board}}\right|\right]$.
- •

Motion smoothness ($E_{\text{smth}}$): Evaluated by aggregating joint angle variations across consecutive control steps, promoting temporally smooth and plausible behaviors.
- •

Contact error ($E_{\text{contact}}$): Defined as the per-step violation of the foot–board contact pattern, i.e., single-foot contact during pushing and double-foot contact during steering.

#### V-A 2 Baselines

To evaluate the effectiveness of HUSKY, we compare it with the following ablated baseline variants:

- •

Pushing style: We consider two baselines: (i) a Tracking-based variant [26] that directly tracks reference skateboarding motions from $\mathcal{M}$, and (ii) a Gait-based variant [25] in which the humanoid’s pushing follows a fixed gait schedule.
- •

Steering strategy: We compare our steering design with a w/o Tilt Guidance baseline, where the policy implicitly learn board tilt angles for steering without physics-guided tilt reference.
- •

Transition mechanism: We evaluate three variants: (i) AMP Transition, which uses phase-specific reference motions, including stepping onto and off the skateboard, and relies on style rewards to guide transitions, (ii) Translation-only, which guides only translational motion while ignoring orientation, underscoring the importance of jointly controlling both position and rotation during phase transitions, and (iii) Mixed Initialization [19] utilizes a balanced 50/50 mixture of pushing and steering phases during reset to facilitate comprehensive phase exploration.

### V-B Main Results

Table III summarizes the overall performance of HUSKY compared to the baselines across metrics. These results demonstrate that HUSKY enables robust humanoid skateboarding with stable, accurate, smooth motions and continuous, reliable phase transitions. The contributions of the key design choices are summarized as follows:

AMP enables flexible and natural pushing. For pushing, the Tracking-based baseline strictly follows reference motions, limiting its adaptability to varying contact timings and velocities and leading to the lowest success rate. The Gait-based baseline, lacking human motion priors, produces less smooth motions and higher contact errors, reflecting its difficulty in generating coordinated, human-like pushing behaviors.

Physics-guided steering enhances heading control. For steering, the w/o Tilt Guidance baseline learns board tilt angles implicitly, which reduces heading accuracy and highlights the importance of explicitly incorporating the lean-to-steer coupling for precise directional control.

Trajectory guidance is essential for phase transitions. For phase transitions, the AMP Transition baseline, which relies solely on full reference motions, achieves moderate success rates but incurs significant contact errors, as the robot fails to explore proper phase switching. The Translation-only baseline, which guides translation while omitting orientation alignment, exhibits poor heading tracking, causing the robot to align with the board direction rather than adopt a side-on posture and making steering control difficult.

### V-C More Analysis

Skateboard Modeling (Fig. 4). We validate the effect of skateboard modeling and visualize the resulting steering trajectories in Fig. 4 (a). Similar to prior simplified models [19], omitting the equality constraint in Eq. (1) prevents board tilting from inducing truck steering, leaving the skateboard able only to glide straight forward with negligible turning capability.

Fig. 4 (b) compares policies trained without tilt guidance under identical steering commands by measuring the range of reachable headings. Without tilt guidance, the achievable heading range is narrow. In contrast, incorporating tilt guidance produces smooth turning trajectories and enables the humanoid to reach a substantially wider range of headings with higher precision. These results demonstrate that tilt guidance is essential for effective and precise turning control.

Fig. 4: Steering Trajectories Visualizations. (a) Omitting lean-to-steer coupling prevents effective steering. (b) Incorporating physics-guided tilt guidance substantially increases the reachable heading range and precision. 

Phase Exploration (Fig. 5). To further analyze the necessity of transition guidance, we train policies without it under two settings: (i) all episodes are initialized to start in the pushing phase, matching our setup, and (ii) a 50/50 mixture of pushing and steering phases, as used in prior work [19] to promote phase exploration. We measure episode length and a steering contact reward, which encourages double-foot board contact and penalizes ground contact during steering.

In both settings, episode length increases rapidly during early training, yet the steering contact reward remains low, indicating persistent incorrect foot–board contact patterns. This suggests that policies trained without transition guidance fail to learn phase transitions, collapsing to a trivial pushing-only behavior and failing to properly execute the steering phase, even under mixed initialization. In contrast, HUSKY discovers correct contact patterns by mid-training, successfully learns foot-mounting transitions, and achieves higher rewards, demonstrating that trajectory-guided transitions are essential for enabling phase switching and avoiding local optima.

Fig. 5: Training Performance Comparison. Episode length (left) and steering contact reward (right). Without transition guidance, the policy fails to maintain correct foot–board contacts. In contrast, the policy discovers correct contact patterns early in training and establishes stable phase transitions.

Trajectories Analysis (Fig. 6). We further examine the humanoid’s skateboarding transitions by analyzing collected trajectory sequences. As shown in Fig. 6, the robot maintains smooth, coordinated whole-body motions with seamless transitions between pushing and steering. The trajectories display consistent foot placement and gradual body pose adjustments, reflecting strong temporal coherence and physical plausibility enabled by our trajectory-guided transitions.

Fig. 6: Transition trajectories analysis. Representative trajectories during phase transitions. The humanoid maintains smooth, coordinated whole-body motions, with seamless transitions between pushing and steering. 

### V-D Real-World Experiments

#### V-D 1 Overall Performance

Overall, Fig. 1 and the supplementary videos demonstrate that HUSKY achieves robust real-world skateboarding across diverse conditions. The system executes complete skateboarding behaviors including pushing, steering, and phase transitions, generalizes to different skateboard platforms, and performs reliably in both indoor and outdoor environments. Lean-to-steer control emerges naturally through body tilting, enabling heading regulation. The humanoid maintains smooth and coordinated foot placements during transitions, withstands external disturbances, and sustains multiple continuous skateboarding cycles.

#### V-D 2 Transition Details

We analyze the transitions from pushing to steering, focusing on detailed humanoid feet motion. In Fig. 7, the transition begins with the foot pushing against the ground to generate propulsion, followed by lifting and placing the foot onto the skateboard. Once on the board, the humanoid performs in-place adjustments, rotating the body to align the torso perpendicular to the skateboard deck, thereby facilitating stable steering. These motions closely match human behaviors and are consistent with our simulation data.

To account for the high friction of real skateboard decks, we apply DR during training, varying friction parameters to improve sim-to-real transfer of foot-mounting and body-alignment behaviors.

Fig. 7: Details of feet motions during transitions. The humanoid pushes off the ground, mounts the skateboard, and adjusts orientation on the board.

Fig. 8: Effect of Skateboard Physical Identification. (a) Applying the compliant board parameters to the stiff board prevents mounting, as the real stiff board does not tilt under the robot’s step. (b) Applying the stiff board parameters to the compliant board causes over-leaning and loss of stability during steering.

#### V-D 3 Role of System Identification

We evaluate the importance of skateboard system identification by focusing on the board’s tilt compliance, which determines how readily the board responds to humanoid leaning. Experiments are conducted using two skateboards with distinct tilt stiffness: one stiffer (black) and one more compliant (pink). As shown in Fig. 1 (a) and (b), when using the identified parameters corresponding to each physical board, the robot successfully performs push-and-steer maneuvers and achieves smooth board mounting and dismounting.

Cross-applying the identified parameters reveals the limitations of mismatched system models. In Fig. 8 (a), when using parameters identified from the compliant board on the stiffer board, the robot fails to mount. In simulation, the board tilts under the robot’s stepping motion, allowing the policy to exploit this compliance for mounting, whereas the real stiff board remains nearly flat, breaking this assumption and preventing successful mounting. Conversely, in Fig. 8 (b), applying the stiff-board parameters to the compliant board causes excessive leaning and loss of stability during steering, since the policy is not trained for such compliant dynamics. These results highlight that accurate identification of board tilt compliance is critical for sim-to-real transfer of humanoid skateboarding policies.

## VI Conclusion and Future Work

In this work, we present HUSKY, a physics-aware learning framework that enables humanoid robots to perform agile skateboarding with active propulsion and lean-to-steer control. By modeling the coupled humanoid–skateboard dynamics and explicitly capturing the relationship between board tilt and truck steering, we decompose the task into pushing, steering, and transition phases and develop phase-specific learning strategies. We further introduce a trajectory-guided transition mechanism to enable smooth and reliable phase switching, which is critical for long-horizon stability. Extensive simulation and real-world experiments demonstrate that HUSKY enables continuous and robust skateboarding behaviors on the Unitree G1 humanoid robot platform.

We emphasize that HUSKY is a principled paradigm with utility beyond skateboarding. Its core mechanisms—kinematic coupling for underactuated tools and transitions between contact topologies—extend to broader tasks. Despite strong simulation and real-world performance, several limitations remain and warrant future investigation.

Perception Integration. The limited camera field of view prevents reliable observation of the board and wheel–ground interactions, restricting perception-driven feedback in the control loop. Incorporating visual state estimation is important for enabling perception-aware skateboarding control.

Complex Terrains. Current experiments are conducted on relatively simple terrains, whereas human skateboarders routinely perform in complex environments such as skateparks while executing acrobatic maneuvers. Extending our framework to such scenarios will require richer motion priors and terrain-adaptive control strategies.

## Acknowledgments

Our training pipeline builds on mjlab [45], we gratefully acknowledge the open-source communities and contributors behind the frameworks, and thank Unitree Robotics [35] for their support of the humanoid hardware used in this work.

## References

- [1] A. Allshire, H. Choi, J. Zhang, D. McAllister, A. Zhang, C. M. Kim, T. Darrell, P. Abbeel, J. Malik, and A. Kanazawa (2025) Visual imitation enables contextual humanoid control. In Proceedings of The Conference on Robot Learning, Proceedings of Machine Learning Research. Cited by: §II-A. 
- [2] H. An, W. Hu, S. Huang, S. Huang, R. Li, Y. Liang, J. Shao, Y. Song, Z. Wang, C. Yuan, et al. (2026) Ai flow: perspectives, scenarios, and approaches. Vicinagearth 3 (1), pp. 1. Cited by: §II-B. 
- [3] D. Belov, A. Erkhov, E. Pestova, I. Osokin, D. Tsetserukou, and P. Osinenko (2025) Quadrupedal robot skateboard mounting via reverse curriculum learning. arXiv preprint arXiv:2505.06561. Cited by: §I, §II-B. 
- [4] Q. Ben, F. Jia, J. Zeng, J. Dong, D. Lin, and J. Pang (2025) Homie: humanoid loco-manipulation with isomorphic exoskeleton cockpit. In Robotics: Science and Systems, Cited by: §I. 
- [5] Z. Fu, Q. Zhao, Q. Wu, G. Wetzstein, and C. Finn (2024) HumanPlus: humanoid shadowing and imitation from humans. In Conference on Robot Learning (CoRL), Cited by: §II-A. 
- [6] J. Gu, F. Yuan, W. Shi, T. Huang, H. Zhang, X. Zhang, Y. Wang, W. Gao, and S. Zhang (2026) SKATER: synthesized kinematics for advanced traversing efficiency on a humanoid robot via roller skate swizzles. arXiv preprint arXiv:2601.04948. Cited by: §I. 
- [7] X. Gu, Y. Wang, and J. Chen (2024) Humanoid-gym: reinforcement learning for humanoid robot with zero-shot sim2real transfer. arXiv preprint arXiv:2404.05695. Cited by: §II-A. 
- [8] X. Gu, Y. Wang, X. Zhu, C. Shi, Y. Guo, Y. Liu, and J. Chen (2024) Advancing humanoid locomotion: mastering challenging terrains with denoising world model learning. In Robotics: Science and Systems, Cited by: §II-A. 
- [9] Z. Gu, J. Li, W. Shen, W. Yu, Z. Xie, S. McCrory, X. Cheng, A. Shamsah, R. Griffin, C. K. Liu, et al. (2026) Humanoid locomotion and manipulation: current progress and challenges in control, planning, and learning. IEEE/ASME Transactions on Mechatronics 31 (2), pp. 2300–2330. Cited by: §II-B. 
- [10] J. Han, W. Xie, J. Zheng, J. Shi, W. Zhang, T. Xiao, and C. Bai (2026) KungfuBot2: learning versatile motion skills for humanoid whole-body control. In Proceedings of the IEEE International Conference on Robotics and Automation (ICRA), Cited by: §I, §II-A. 
- [11] T. He, J. Gao, W. Xiao, Y. Zhang, Z. Wang, J. Wang, Z. Luo, G. He, N. Sobanbabu, C. Pan, Z. Yi, G. Qu, K. Kitani, J. Hodgins, L. ”. Fan, Y. Zhu, C. Liu, and G. Shi (2025) ASAP: aligning simulation and real-world physics for learning agile humanoid whole-body skills. Robotics: Science and Systems. Cited by: §I, §II-A. 
- [12] T. He, Z. Luo, X. He, W. Xiao, C. Zhang, W. Zhang, K. M. Kitani, C. Liu, and G. Shi (2024) OmniH2O: universal and dexterous human-to-humanoid whole-body teleoperation and learning. In 8th Annual Conference on Robot Learning, Cited by: §II-A. 
- [13] K. Huang, H. Feng, W. Meng, T. Wei, and T. Hu (2025) Learning-based quadruped robot framework for locomotion on dynamic rigid platforms. In 2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 17746–17753. Cited by: §II-B. 
- [14] T. Huang, J. Ren, H. Wang, Z. Wang, Q. Ben, M. Wen, X. Chen, J. Li, and J. Pang (2025) Learning humanoid standing-up control across diverse postures. arXiv preprint arXiv:2502.08378. Cited by: TABLE VI, §I. 
- [15] H. Jeong and D. D. Lee (2016) Efficient learning of stand-up motion for humanoid robots with bilateral symmetry. In 2016 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 1544–1549. Cited by: §I. 
- [16] A. S. Kuleshov (2006) Mathematical model of the skateboard. In ISBS-Conference Proceedings Archive, Cited by: §II-B. 
- [17] Y. Li, Y. Zhang, W. Xiao, C. Pan, H. Weng, G. He, T. He, and G. Shi (2025) Hold my beer: learning gentle humanoid locomotion and end-effector stabilization control. External Links: 2505.24198, Link Cited by: §I. 
- [18] Q. Liao, T. E. Truong, X. Huang, G. Tevet, K. Sreenath, and C. K. Liu (2025) Beyondmimic: from motion tracking to versatile humanoid control via guided diffusion. arXiv preprint arXiv:2508.08241. Cited by: §I. 
- [19] H. Liu, S. Teng, B. Liu, W. Zhang, and M. Ghaffari (2025) Discrete-time hybrid automata learning: legged locomotion meets skateboarding. arXiv preprint arXiv:2503.01842. Cited by: TABLE I, §I, §I, §II-B, 3rd item, §V-C, §V-C. 
- [20] J. Long, J. Ren, M. Shi, Z. Wang, T. Huang, P. Luo, and J. Pang (2025) Learning humanoid locomotion with perceptive internal model. In 2025 IEEE International Conference on Robotics and Automation (ICRA), pp. 9997–10003. Cited by: §I, §II-A. 
- [21] V. Makoviychuk, L. Wawrzyniak, Y. Guo, M. Lu, K. Storey, M. Macklin, D. Hoeller, N. Rudin, A. Allshire, A. Handa, et al. (2021) Isaac gym: high performance gpu-based physics simulation for robot learning. arXiv preprint arXiv:2108.10470. Cited by: §II-A. 
- [22] E. Mikkola (2023) Online planning and control of physics-based skateboarding animation. Master’s thesis, Aalto University, School of Science. External Links: Link Cited by: §I, §II-B. 
- [23] M. Mittal, P. Roth, J. Tigue, A. Richard, O. Zhang, P. Du, A. Serrano-Muñoz, X. Yao, R. Zurbrügg, N. Rudin, et al. (2025) Isaac lab: a gpu-accelerated simulation framework for multi-modal robot learning. arXiv preprint arXiv:2511.04831. Cited by: §-K, §II-A, §V-A. 
- [24] K. Ogata (2010) Modern control engineering. Prentice hall. Cited by: §IV-E1. 
- [25] Open-X-Humanoid (2024) TienKung-lab: an open-source research platform for humanoid robots. GitHub. Note: https://github.com/Open-X-Humanoid/TienKung-Lab Cited by: §-D, 1st item. 
- [26] X. B. Peng, P. Abbeel, S. Levine, and M. Van de Panne (2018) Deepmimic: example-guided deep reinforcement learning of physics-based character skills. ACM Transactions On Graphics (TOG) 37 (4), pp. 1–14. Cited by: §-D, §II-A, §IV-B, 1st item. 
- [27] X. B. Peng, Z. Ma, P. Abbeel, S. Levine, and A. Kanazawa (2021) Amp: adversarial motion priors for stylized physics-based character control. ACM Transactions on Graphics (ToG) 40 (4), pp. 1–20. Cited by: §I. 
- [28] I. Radosavovic, T. Xiao, B. Zhang, T. Darrell, J. Malik, and K. Sreenath (2024) Real-world humanoid locomotion with reinforcement learning. Science Robotics 9 (89), pp. eadi9579. Cited by: §I, §II-A. 
- [29] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov (2017) Proximal policy optimization algorithms. arXiv preprint arXiv:1707.06347. Cited by: §V-A. 
- [30] J. Shi, X. Liu, D. Wang, S. Schwertfeger, C. Zhang, F. Sun, C. Bai, X. Li, et al. (2026) Adversarial locomotion and motion imitation for humanoid policy learning. Advances in Neural Information Processing Systems 38, pp. 73918–73949. Cited by: §I. 
- [31] H. Song, D. Qu, Y. Yao, Q. Chen, Q. Lv, Y. Tang, M. Shi, G. Ren, M. Yao, B. Zhao, et al. (2025) Hume: introducing system-2 thinking in visual-language-action model. arXiv preprint arXiv:2505.21432. Cited by: §I. 
- [32] N. Takasugi, K. Kojima, S. n. Nozawa, Y. Kakiuchi, K. Okada, and M. i. Inaba (2016) Real-time skating motion control of humanoid robots for acceleration and balancing. In 2016 IEEE/RSJ International Conference on Intell igent Robots and Systems (IROS), pp. 1356–1363. Cited by: §I, §II-B. 
- [33] N. Takasugi, K. Kojima, S. n. Nozawa, F. Sugai, K. Yohei, K. Okada, and M. Inaba (2018) Extended three-dimensional walking and skating motion generation for multiple noncoplanar contacts with anisotropic friction: application to walk and skateboard and roller skate. IEEE Robotics and Automation Letters 4 (1), pp. 9–16. Cited by: §I, §II-B. 
- [34] E. Todorov, T. Erez, and Y. Tassa (2012) MuJoCo: a physics engine for model-based control. In 2012 IEEE/RSJ International Conference on Intelligent Robots and Systems, pp. 5026–5033. External Links: Document Cited by: §-A, §V-A. 
- [35] Unitree Robotics (2025) Humanoid robot G1_Humanoid Robot Functions_Humanoid Robot Price — Unitree Robotics. Note: https://www.unitree.com/g1/ External Links: Link Cited by: §IV-A, Acknowledgments. 
- [36] B. Varszegi, D. Takacs, and G. r. Stepan (2015) Skateboard: a human controlled non-holonomic syste m. In International Design Engineering Technical Confe rences and Computers and Information in Engineering Conferenc e, Vol. 57168, pp. V006T10A066. Cited by: §-A, §II-B, §III-A. 
- [37] D. Wang, X. Wang, X. Liu, J. Shi, Y. Zhao, C. Bai, and X. Li (2025) MoRE: mixture of residual experts for humanoid lifelike gaits learning on complex terrains. arXiv preprint arXiv:2506.08840. Cited by: §I, §II-A. 
- [38] H. Wang, W. Zhang, R. Yu, T. Huang, J. Ren, F. Jia, Z. Wang, X. Niu, X. Chen, J. Chen, et al. (2025) PhysHSI: towards a real-world generalizable and natural humanoid-scene interaction system. arXiv preprint arXiv:2510.11072. Cited by: §I, §II-A. 
- [39] H. Weng, Y. Li, N. Sobanbabu, Z. Wang, Z. Luo, T. He, D. Ramanan, and G. Shi (2025) Hdmi: learning interactive humanoid whole-body control from human videos. arXiv preprint arXiv:2509.16757. Cited by: §I, §II-A. 
- [40] W. Xie, C. Bai, J. Shi, J. Yang, Y. Ge, W. Zhang, and X. Li (2025) Humanoid whole-body locomotion on narrow terrain via dynamic balance and reinforcement learning. arXiv preprint arXiv:2502.17219. Cited by: §II-A. 
- [41] W. Xie, J. Han, J. Zheng, H. Li, X. Liu, J. Shi, W. Zhang, C. Bai, and X. Li (2026) Kungfubot: physics-based humanoid whole-body control for learning highly-dynamic skills. Advances in Neural Information Processing Systems 38, pp. 62406–62433. Cited by: §I, §II-A. 
- [42] Z. Xu, M. Al-Khulaqui, H. Ma, J. Wang, Q. Xin, Y. You, M. Zhou, D. Xiang, and S. Zhang (2024) Optimization based dynamic skateboarding of quadrupedal robot. In 2024 IEEE International Conference on Robotics and Automation (ICRA), pp. 8058–8064. Cited by: §I, §II-B. 
- [43] L. Yang, X. Huang, Z. Wu, A. Kanazawa, P. Abbeel, C. Sferrazza, C. K. Liu, R. Duan, and G. Shi (2025) Omniretarget: interaction-preserving data generation for humanoid whole-body loco-manipulation and scene interaction. arXiv preprint arXiv:2509.26633. Cited by: §I. 
- [44] S. Yang, Y. Lu, and S. Li (2013) An overview on vehicle dynamics. International Journal of Dynamics and Control 1 (4), pp. 385–395. Cited by: §IV-C. 
- [45] K. Zakka, Q. Liao, B. Yi, L. L. Lay, K. Sreenath, and P. Abbeel (2026) Mjlab: a lightweight framework for gpu-accelerated robot learning. External Links: 2601.22074, Link Cited by: §-K, §II-A, §V-A, Acknowledgments. 
- [46] Y. Ze, Z. Chen, J. P. Araújo, Z. Cao, X. B. Peng, J. Wu, and C. K. Liu (2025) TWIST: teleoperated whole-body imitation system. arXiv preprint arXiv:2505.02833. Cited by: §II-A. 
- [47] Y. Ze, S. Zhao, W. Wang, A. Kanazawa, R. Duan, P. Abbeel, G. Shi, J. Wu, and C. K. Liu (2025) TWIST2: scalable, portable, and holistic humanoid data collection system. External Links: 2511.02832, Link Cited by: §II-A. 
- [48] C. Zhang, W. Xiao, T. He, and G. Shi (2024) WoCoCo: learning whole-body humanoid control with sequential contacts. External Links: 2406.06005, Link Cited by: §I, §IV-D. 
- [49] Y. Zhang, Y. Yuan, P. Gurunath, I. Gupta, S. Omidshafiei, A. Agha-mohammadi, M. Vazquez-Chanlatte, L. Pedersen, T. He, and G. Shi (2025) FALCON: learning force-adaptive humanoid loco-manipulation. arXiv preprint arXiv:2505.06776. Cited by: §I, §II-A. 
- [50] Z. Zhuang, S. Yao, and H. Zhao (2024) Humanoid parkour learning. arXiv preprint arXiv:2406.10759. Cited by: §II-A. 

### -A Derivation of Skateboard Equality Constraint

This appendix derives the kinematic relationship between the deck tilt angle $\gamma$ and the wheel axle steering angle $\sigma$ for a skateboard truck with fixed rake angle $\lambda$. The derivation follows a two-stage rotation sequence constrained by the wheel-ground contact condition [36]. In Fig. 9 (a), place the origin at the deck center projection $M=(0,0,0)$ with the $xy$-plane coinciding with the ground plane. Define:

- •

Truck pivot center: $C=(0,0,h)$ where $h$ is the truck height
- •

Initial wheel positions: $E=(0,w,h)$, $F=(0,-w,h)$ where $2w$ is the truck width
- •

Kingpin axis $BC$ lies in the horizontal plane at fixed angle $\lambda$ relative to the $x$-axis

$\eta$-rotation about kingpin axis $BC$. Transforms wheel positions to:

$\displaystyle E^{\prime}$

$\displaystyle=\bigl(w\sin\eta\sin\lambda,\;w\cos\eta,\;h-w\sin\eta\cos\lambda\bigr)$

(16)

$\displaystyle F^{\prime}$

$\displaystyle=\bigl(-w\sin\eta\sin\lambda,\;-w\cos\eta,\;h+w\sin\eta\cos\lambda\bigr)$

(17)

$\gamma$-rotation about $x$-axis. The board tilt corresponds to a rotation by angle $\gamma$ about the $x$-axis. To rigorously derive the coordinate transformation, we introduce auxiliary points that exploit the geometry of rotation about a coordinate axis (Fig. 9 (b)). For wheel $E^{\prime}$, we define:

- •

$M_{E^{\prime}}=(x_{E^{\prime}},0,0)$: orthogonal projection of $E^{\prime}$ onto the $X$-axis
- •

The segment $M_{E^{\prime}}\text{-}E^{\prime}$ lies in the plane $x=x_{E^{\prime}}$, perpendicular to the rotation axis
- •

Rotation about the $x$-axis preserves $x$-coordinates and moves $E^{\prime}$ along a circular arc centered at $M_{E^{\prime}}$ with radius $r_{E}=\|M_{E^{\prime}}\text{-}E^{\prime}\|$

Let $\alpha_{E}$ denote the angle between segment $M_{E^{\prime}}\text{-}E^{\prime}$ and the positive $z$-axis. By construction:

$r_{E}\sin\alpha_{E}=y_{E^{\prime}},\qquad r_{E}\cos\alpha_{E}=z_{E^{\prime}}$

(18)

After rotation by $\gamma$, the angle between $M_{E^{\prime}}\text{-}E^{\prime\prime}$ and the $z$-axis becomes $\alpha_{E}-\gamma$. Applying trigonometric addition formulas:

$\displaystyle y_{E^{\prime\prime}}$

$\displaystyle=r_{E}\sin(\alpha_{E}-\gamma)=y_{E^{\prime}}\cos\gamma-z_{E^{\prime}}\sin\gamma$

(19)

$\displaystyle z_{E^{\prime\prime}}$

$\displaystyle=r_{E}\cos(\alpha_{E}-\gamma)=z_{E^{\prime}}\cos\gamma+y_{E^{\prime}}\sin\gamma$

(20)

with $x_{E^{\prime\prime}}=x_{E^{\prime}}$ preserved by the rotation symmetry. Analogous definitions for $F^{\prime}$ yield:

$\displaystyle x_{F^{\prime\prime}}$

$\displaystyle=x_{F^{\prime}}$

(21)

$\displaystyle y_{F^{\prime\prime}}$

$\displaystyle=y_{F^{\prime}}\cos\gamma-z_{F^{\prime}}\sin\gamma$

(22)

$\displaystyle z_{F^{\prime\prime}}$

$\displaystyle=z_{F^{\prime}}\cos\gamma+y_{F^{\prime}}\sin\gamma$

(23)

Substituting the expressions for $E^{\prime}$ and $F^{\prime}$ gives the complete transformed coordinates.

Wheel-Ground Contact Constraint. For both wheels to maintain ground contact simultaneously, their $z$-coordinates must be equal ($z_{E^{\prime\prime}}=z_{F^{\prime\prime}}$):

$\displaystyle(h-w\sin\eta\cos\lambda)\cos\gamma+w\cos\eta\sin\gamma$

(24)

$\displaystyle=(h+w\sin\eta\cos\lambda)\cos\gamma-w\cos\eta\sin\gamma$

(25)

Simplifying yields the fundamental constraint:

$\cot\eta=\cos\lambda\cot\gamma$

(26)

Steering Angle Definition. In Fig. 9 (c), the steering angle $\sigma$ is defined geometrically from the projection of $E^{\prime\prime}$ onto the $xy$-plane relative to the rotated truck center $C^{\prime\prime}=(0,-h\sin\gamma,h\cos\gamma)$:

$\tan\sigma=\frac{x_{E^{\prime\prime}}}{y_{E^{\prime\prime}}+h\sin\gamma}$

(27)

which simplifies to:

$\tan\sigma\,(\cos\eta\cos\gamma+\sin\eta\cos\lambda\sin\gamma)=\sin\eta\sin\lambda$

(28)

Substituting Eq. (26) into Eq. (28):

$\displaystyle\tan\sigma\cos\lambda\left(\frac{\cos^{2}\gamma+\sin^{2}\gamma}{\sin\gamma}\right)$

$\displaystyle=\sin\lambda$

(29)

Finally it yields the exact kinematic relationship, as illustrated in Eq (1):

$\tan\sigma=\tan\lambda\cdot\sin\gamma$

(30)

We embed this equivalent relationship into simulation using two implementations: (i) enforcing the constraint via MuJoCo equality constraints [34], and (ii) directly setting the corresponding steer angle as a function of the tilt angle within the simulation environment. Both implementations produce similar kinematic behaviors in practice.

Fig. 9: Kinematic geometry of a skateboard truck. (a) Rotating about the truck pivot axis. (b) Geometric construction for $\gamma$-rotation. (c) Definition of steering angle $\sigma$ from top view.

TABLE IV: Skateboard Bodies

| Name | Position | Type | Size |
| --- | --- | --- | --- |
| Skateboard deck | 0 0 0 | Box | 0.8 0.2 0.02 |
| Front truck | 0 0 -0.09 | Box | 0.1 0.02 0.02 |
| Front left wheel | 0 0.07 0 | Cylinder | 0.03 0.02 |
| Front right wheel | 0 -0.07 0 | Cylinder | 0.03 0.02 |
| Rear truck | 0 0 -0.09 | Box | 0.1 0.02 0.02 |
| Rear left wheel | 0 0.07 0 | Cylinder | 0.03 0.02 |
| Rear right wheel | 0 -0.07 0 | Cylinder | 0.03 0.02 |

TABLE V: Skateboard Joints

| Name | Type | Joint Axis | Range |
| --- | --- | --- | --- |
| Board tilt joint | Hinge | -1 0 0 | (-0.2, 0.2) |
| Front truck joint | Hinge | 0 0 1 | (-0.1, 0.1) |
| Rear truck joint | Hinge | 0 0 -1 | (-0.1, 0.1) |
| Wheel joints | Hinge | 0 1 0 | Continuous |

### -B Skateboard Model

Fig. 10: Skateboard Model in Training. Red and blue markers indicate stabel foot placement points, while thelight green areas denote collision zones used for foot-board collision detection.

The key components of our simplified skateboard model in MuJoCo are summarized in Table IV and Table V. In simulation, the wheel–ground contact is modeled with six dimensions (condim = 6), including two tangential, one torsional, and two rolling directions, to realistically capture wheel–ground interactions. The rolling friction coefficient is set to 0.001 to reflect low-resistance wheel motion. As shown in Fig. 10, two virtual markers are positioned above the trucks to guide stable foot contacts, as illustrated by the blue and red spheres.

TABLE VI: Task Reward terms and weights.

| Term | Expression | Weight | Meaning |
| --- | --- | --- | --- |
| Pushing Phase $r_{t}^{\text{push}}$ | | | |
| Linear velocity tracking | `$\exp(-\|v_{\rm board}-v_{\rm cmd}\|^{2}/\sigma_{v}^{2})$` | 3.0 | Track commanded forward velocity |
| Yaw alignment | $\exp(-\lvert\psi_{\rm robot}-\psi_{\rm board}\rvert^{2}/\sigma_{\rm yaw}^{2})$ | 1.0 | Align robot yaw with skateboard during pushing |
| Feet air time | $\mathbb{I}(T_{\text{air}}^{\rm left\_foot}\in[T_{\text{air}}^{\min},T_{\text{air}}^{\max}])\cdot\mathbb{I}(v_{\rm cmd}>v_{\rm th})$ | 3.0 | Encourage proper left-foot lift timing during pushing |
| Ankle parallel [14] | $\mathbb{I}(\mathrm{Var}(z_{\rm left\_ankle})<0.05\ )\cdot\mathbb{I}(\text{left foot on ground}))$ | 0.5 | Encourage left foot to remain parallel during pushing |
| AMP style reward | $\alpha\cdot\max\left(0,\ 1-{1}/{4}(d-1)^{2}\right)$ | 5.0 | Encourage human-like natural pushing behavior |
| Steering Phase $r_{t}^{\text{steer}}$ | | | |
| Steer feet contact | $2*\,\mathbb{I}(\text{both feet on board})-\mathbb{I}(\text{left foot on ground})$ | 3.0 | Encourage both feet on board and avoid ground contact |
| Joint position deviation | $\exp(-\lVert\bm{\theta}_{t}-\hat{\bm{\theta}}_{t}\rVert_{2}^{2}/\sigma_{\rm jpos}^{2})$ | 1.5 | Maintain nominal humanoid steering pose |
| Heading tracking | $\exp(-(\psi_{\rm board}-\psi)^{2}/\sigma_{\psi}^{2})$ | 5.0 | Track desired board direction |
| Board tilt tracking | $\exp(-(\gamma-\gamma_{\rm ref})^{2}/\sigma_{\gamma}^{2})$ | 4.0 | Align board lean with physics-guided reference |
| Feet marker distance | $\exp(-\lVert\bm{p}_{\rm foot}-\bm{p}_{\rm marker}\rVert_{2}^{2}/\sigma_{m}^{2})$ | 1.0 | Encourage feet near preferred foot markers |
| Transition $r_{t}^{\text{trans}}$ | | | |
| Keybody position tracking | $\exp(-\lVert\bm{p}^{\mathcal{K}}_{t}-\hat{\bm{p}}^{\mathcal{K}}_{t}\rVert_{2}^{2}/\sigma_{\rm pos}^{2})$ | 10.0 | Follow trajectory-planned keybody positions |
| Keybody orientation tracking | $\exp(-\lVert\bm{q}^{\mathcal{K}}_{t}\ominus\bm{q}^{\mathcal{K}}_{t}\rVert_{2}^{2}/\sigma_{\rm rot}^{2})$ | 10.0 | Follow trajectory-planned keybody orientations |
| Regularization $r_{t}^{\text{reg}}$ | | | |
| Skateboard wheel contact | $\mathbb{I}\big(\sum_{i=1}^{4}c_{i}=4\big)$ | 0.5 | Reward full wheel contact, avoid unrealistic detachment |
| Joint position limits | $\mathbb{I}(\bm{q}_{t}\notin[\bm{q}_{\rm min},\bm{q}_{\rm max}])$ | -5.0 | Keep joints within safe limits |
| Joint velocity | $\lVert\dot{\bm{q}}_{t}\rVert_{2}^{2}$ | -1e-3 | Penalize high joint speeds |
| Joint acceleration | $\lVert\ddot{\bm{q}}_{t}\rVert_{2}^{2}$ | -2.5e-7 | Penalize abrupt joint accelerations |
| Joint torque | $\lVert\bm{\tau}_{t}\rVert_{2}^{2}$ | -1e-6 | Penalize excessive torque |
| Action rate | $\lVert\bm{a}_{t}-\bm{a}_{t-1}\rVert_{2}^{2}$ | -0.1 | Encourage smooth actions |
| Action smoothness | $\lVert\bm{a}_{t}-2\bm{a}_{t-1}+\bm{a}_{t-2}\rVert_{2}^{2}$ | -0.1 | Reduce oscillations in control commands |
| Collision | $\mathbb{I}_{\rm collision}$ | -10.0 | Penalize self-collisions |

### -C Reward Functions

The reward terms, corresponding to pushing, steering, transitions, and regularization, are summarized in Table VI.

TABLE VII: Hyperparameters related to PPO.

| Hyperparameter | Value |
| --- | --- |
| Optimizer | Adam |
| Batch size | 4096 |
| Mini Batches | 4 |
| Learning epoches | 5 |
| Entropy coefficient | 0.005 |
| Value loss coefficient | 1.0 |
| Clip param | 0.2 |
| Max grad norm | 1.0 |
| Init noise std | 1.0 |
| Learning rate | 1e-3 |
| Desired KL | 0.01 |
| GAE decay factor($\lambda$) | 0.95 |
| GAE discount factor($\gamma$) | 0.99 |
| Actor MLP size | [512, 256, 128] |
| Critic MLP size | [512, 256, 128] |
| MLP Activation | ELU |

### -D Training Details

We define a skateboarding cycle of 6 seconds with a hybrid phase structure, including a pushing phase (40%), a foot-mounting transition phase (10%), a steering phase (45%), and a dismounting transition phase (5%). The phase variable $\Phi\in[0,1)$ is divided into Pushing $[0,0.4]$, Mounting $[0.4,0.5]$, Steering $[0.5,0.95]$, and Dismounting $[0.95,1.0)$. All parallel envs initialize from Pushing, with rewards computed according to the active phase. The RL policies are trained on an NVIDIA RTX 5080 server, with each iteration taking approximately 2–3 seconds. The tracking-based baseline follows DeepMimic [26] style, while the gait-based uses a periodic gait clock [25]. Training a policy for real-world deployment requires roughly 20 hours in total. The PPO hyperparameters used are summarized in Table VII.

### -E Foot Contact Detection

To accurately detect foot contacts with the ground and skateboard, we employ separate contact sensors for each foot–surface pair: left foot–ground, right foot–ground, left foot–board, and right foot–board. These sensors filter the corresponding contact interactions to provide reliable feedback.

In addition, to prevent foot penetration during training, small contact collision regions are placed on the skateboard at the designated foot placement locations. These regions ensure that only intended foot–board contacts are registered, preventing the policy from exploiting unintended collisions with other parts of the skateboard to obtain contact rewards. As shown in Fig. 10, the active collision regions are highlighted as light green shaded areas on the board.

Fig. 11: Key body reference poses. (a) Default pose used for policy training. (b) Reference pose for the pushing phase. (c) Reference pose for the steering phase. All poses are annotated from the human motion dataset $\mathcal{M}$ to ensure realistic humanoid posture configuration.

### -F Reference Pose

The initial pose used at the start of training is shown in Fig. 11 (a), while the canonical reference poses for the pushing and steering phases are shown in Fig. 11 (b) and Fig. 11 (c). All these poses are annotated from the human motion dataset $\mathcal{M}$ to ensure realistic posture and limb configurations.

The key bodies used to define these poses include the pelvis, torso, left and right hips, knees, and ankles, as well as the left and right shoulders, elbows, and wrists. Representing the humanoid with these key bodies provides a compact yet expressive description of its configuration, facilitating smooth and effective transitions between phases.

### -G Evaluations on More Terrains

While our experiments were conducted on flat ground, the real-world indoor and outdoor testing environments already contained tile gaps and varying frictions. Our heavy DR strategy ensures that the policy manages these unmodeled surface irregularities. We evaluated HUSKY on inclined slopes ($5^{\circ}$–$10^{\circ}$) and steps ($3-6cm$) (Fig. 12), with results in Table VIII confirming its adaptability to uneven terrains. We acknowledge that extreme scenarios, such as vertical ramps or bowl parks, pose significant risks for humanoids and require vision-based planning beyond the current scope.

TABLE VIII: Evaluations on More Terrains

| Terrain Settings | $E_{\text{succ}}\!\uparrow$ | $E_{\text{smth}}\!\downarrow$ | $E_{\text{contact}}\!\downarrow$ |
| --- | --- | --- | --- |
| HUSKY-Slope | ${{95.02}}\!\pm\!{0.14}$ | ${0.038}\!\pm\!{0.006}$ | ${0.001}\!\pm\!{0.001}$ |
| HUSKY-Steps | ${{89.21}}\!\pm\!{0.25}$ | ${0.042}\!\pm\!{0.009}$ | ${0.003}\!\pm\!{0.002}$ |
| HUSKY-Flat Ground | ${{100.00}}\!\pm\!{0.00}$ | ${0.033}\!\pm\!{0.005}$ | ${0.001}\!\pm\!{0.001}$ |

Fig. 12: Visualizations on more terrains. HUSKY maintains robust zero-shot performance on unseen terrains including slopes and steps. 

### -H Results of Skateboard Identification

The gains of the PD controller were determined via system identification for two skateboards. The moment of inertia ($I$) of each plant was calculated using the formula for a rectangular prism, resulting in $I=7.15\times 10^{-3}~\mathrm{kg\cdot m^{2}}$ for the first skateboard and $I=8.70\times 10^{-3}~\mathrm{kg\cdot m^{2}}$ for the second.

Analysis of the experimental decaying oscillation responses confirmed that both systems exhibited underdamped second-order dynamics. For the first skateboard, an oscillation period of $T=0.107~\mathrm{s}$ was observed, with successive peak amplitudes of $\theta(t)=0.614$ and $\theta(t+T)=0.0108$. This yielded controller gains of $K_{p}=34.835$ and $K_{d}=0.540$. The second skateboard demonstrated a period of $T=0.185~\mathrm{s}$, with peak amplitudes of $\theta(t)=0.583$ and $\theta(t+T)=0.0081$, which resulted in gains of $K_{p}=14.677$ and $K_{d}=0.402$.

We model skateboard suspension via a lean-to-steer coupling using an equivalent spring–damper model. While abstracting detailed bushing deformation, it captures the dominant kinematic relationship within a $15^{\circ}$ roll range, which is critical for steering. We provide two-fold evidence to support physics fidelity. (1) A board-tilt response (Fig. 13 (a)) during mounting validates transient dynamics. A free-decay roll response (Fig. 13 (b)) shows close alignment between hardware and the identified model in decaying oscillation; (2) We clarify although a flat deck is used, spatial guidance and foot markers ensure contact remains within the stable central region, avoiding unmodeled kicktails. And DR of CoM offsets and surface friction mitigates sensitivity to simplified geometry.

Fig. 13: Board-tilt response between sim and real. The board-tilt response curves during mounting and the board-tilt decaying results demonstrate the physics fidelity of our skateboard modeling approach. 

### -I Effects of Transition Design

Our key insight is leveraging explicit guidance as a minimal prior to prune the search space, not as a hard-coded constraint. In Table IX, HUSKY maintains high performance even under Canonical Pose Perturbation ($\pm 5cm$), Transition Duration Scaling ($\pm 20\%$), and Interpolation Variants (Spline), showing that the policy is not overfitted to specific trajectories. Under external forces, the agent prioritizes stability over following trajectories (Fig. 14). This ability to deviate from the heuristics proves the policy mastered the underlying balancing physics, offering a scalable approach for multi-phase tasks.

TABLE IX: Sensitivity Analysis of Transition

| Transition Settings | $E_{\text{succ}}\!\uparrow$ | $E_{\text{smth}}\!\downarrow$ | $E_{\text{contact}}\!\downarrow$ |
| --- | --- | --- | --- |
| Pose-Perturbed | ${{99.63}}\!\pm\!{0.12}$ | ${0.037}\!\pm\!{0.007}$ | ${0.002}\!\pm\!{0.001}$ |
| Time-Scaled | ${{100.00}}\!\pm\!{0.00}$ | ${0.035}\!\pm\!{0.003}$ | ${0.001}\!\pm\!{0.002}$ |
| Path-Varied | ${{98.54}}\!\pm\!{0.93}$ | ${0.033}\!\pm\!{0.004}$ | ${0.002}\!\pm\!{0.002}$ |
| HUSKY | ${{100.00}}\!\pm\!{0.00}$ | ${0.033}\!\pm\!{0.005}$ | ${0.001}\!\pm\!{0.001}$ |

Fig. 14: Humanoids explore beyond heuristic transition. Humanoid deviates from the planned trajectories proves the policy mastered the underlying balancing physics instead of rigidly following heuristics. 

### -J More Skateboards

We further evaluate HUSKY on a variety of skateboard platforms. Results show that the humanoid successfully performs skateboarding behaviors, including pushing, steering, and phase transitions. As shown in Fig. 15, these results confirm the generality and effectiveness of our approach.

Fig. 15: Humanoid Skateboarding on Diverse Boards. HUSKY enables the humanoid to perform skateboarding behaviors across multiple skateboard platforms, demonstrating the generality and robustness of our method.

### -K More Findings

We conducted comparative experiments across different simulation frameworks. While IsaacLab [23] offers superior parallelization, policies trained within this environment frequently failed during sim-to-sim validation due to excessive foot-skateboard slippage. These issues were resolved upon integrating mjlab [45] for fine-grained simulation. The success of mjlab deployment suggests that its underlying physics engine provides a more accurate representation of the non-linear friction and contact dynamics crucial for skating.