// Defines what every egg state must do.
public interface IEggState
{
    void Enter();
    void Tick(DeviceType heldDevice, float deltaTime);
    void Exit();
}
